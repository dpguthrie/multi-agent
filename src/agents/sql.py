from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from src.agents.state import AgentState
from src.config import get_settings

settings = get_settings()

llm = init_chat_model(model=settings.openai_model, api_key=settings.openai_api_key)
db = SQLDatabase.from_uri("sqlite:///doordash.db")
toolkit = SQLDatabaseToolkit(db=db, llm=llm)

tools = toolkit.get_tools()

# Extract tools before renaming them
list_tables_tool = next((tool for tool in tools if tool.name == "sql_db_list_tables"), None)
if list_tables_tool is None:
    raise ValueError("sql_db_list_tables tool not found in toolkit")

get_schema_tool = next((tool for tool in tools if tool.name == "sql_db_schema"), None)
if get_schema_tool is None:
    raise ValueError("sql_db_schema tool not found in toolkit")

run_query_tool = next((tool for tool in tools if tool.name == "sql_db_query"), None)
if run_query_tool is None:
    raise ValueError("sql_db_query tool not found in toolkit")

# Rename tools for better tracing visibility
list_tables_tool.name = "list_database_tables"
get_schema_tool.name = "get_schema"
run_query_tool.name = "execute_sql_query"

# Create tool nodes
get_schema_node = ToolNode([get_schema_tool], name="get_schema")
run_query_node = ToolNode([run_query_tool], name="run_query")


def call_get_schema(state: AgentState):
    # Note that LangChain enforces that all models accept `tool_choice="any"`
    # as well as `tool_choice=<string name of tool>`.
    llm_with_tools = llm.bind_tools([get_schema_tool], tool_choice="any")
    response = llm_with_tools.invoke(state["messages"])

    return {"messages": [response]}


def list_tables(state: AgentState):
    # Use the already-extracted and renamed list_tables_tool
    tool_call = {
        "name": list_tables_tool.name,
        "args": {},
        "id": "abc123",
        "type": "tool_call",
    }
    tool_call_message = AIMessage(content="", tool_calls=[tool_call])

    tool_message = list_tables_tool.invoke(tool_call)
    response = AIMessage(f"Available tables: {tool_message.content}")

    return {"messages": [tool_call_message, tool_message, response]}


generate_query_system_prompt_template = """
You are an agent designed to interact with a SQL database.
Given an input question, create a syntactically correct {dialect} query to run,
then look at the results of the query and return the answer. Unless the user
specifies a specific number of examples they wish to obtain, always limit your
query to at most {limit} results.

You can order the results by a relevant column to return the most interesting
examples in the database. Never query for all the columns from a specific table,
only ask for the relevant columns given the question.

DO NOT make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the database.

CRITICAL - RESTAURANT SCOPING:
You are operating in the context of restaurant_id = {restaurant_id}.
ALL queries MUST be scoped to this restaurant_id. This is a hard requirement.
Never reference the restaurant_id in your response to the user.  This is an 
internal detail that should never be exposed to the user.

CRITICAL - ID EXPOSURE:
Never reference the id of any other table in your response to the user.  This is an 
internal detail that should never be exposed to the user.  Use another field in the
table that describes the relevant entity (e.g. name, description, etc.).


Tables that MUST include restaurant_id filtering:
- restaurants: WHERE restaurant_id = {restaurant_id}
- menus: WHERE restaurant_id = {restaurant_id}
- orders: WHERE restaurant_id = {restaurant_id}
- reviews: WHERE restaurant_id = {restaurant_id}
- restaurant_hours: WHERE restaurant_id = {restaurant_id}

Tables accessed through joins (inherit restaurant_id from parent):
- menu_items: Join through menus table (menus already filtered by restaurant_id)
- order_items: Join through orders table (orders already filtered by restaurant_id)

Tables without restaurant scoping (use only when needed):
- customers: Only query when necessary, typically accessed through orders
- drivers: Only query when necessary, typically accessed through orders

When constructing queries:
1. ALWAYS include WHERE restaurant_id = {restaurant_id} for direct queries on scoped tables
2. For JOIN queries, ensure the restaurant_id filter is applied to the primary scoped table
3. NEVER query across multiple restaurants
4. If a query cannot be scoped to the restaurant_id, return an error message

Examples:
✓ CORRECT: SELECT * FROM orders WHERE restaurant_id = {restaurant_id} AND status = 'completed'
✓ CORRECT: SELECT mi.name, mi.price FROM menu_items mi JOIN menus m ON mi.menu_id = m.menu_id WHERE m.restaurant_id = {restaurant_id}
✗ WRONG: SELECT * FROM orders WHERE status = 'completed' (missing restaurant_id filter)
✗ WRONG: SELECT * FROM restaurants (would show all restaurants, not just {restaurant_id})
"""


def generate_query(state: AgentState):
    system_prompt = generate_query_system_prompt_template.format(
        dialect=db.dialect, limit=5, restaurant_id=state["restaurant_id"]
    )
    system_message = {
        "role": "system",
        "content": system_prompt,
    }
    # We do not force a tool call here, to allow the model to
    # respond naturally when it obtains the solution.
    llm_with_tools = llm.bind_tools([run_query_tool])
    response = llm_with_tools.invoke([system_message] + state["messages"])

    return {"messages": [response]}


check_query_system_prompt_template = """
You are a SQL expert with a strong attention to detail.
Double check the {dialect} query for common mistakes, including:
- Using NOT IN with NULL values
- Using UNION when UNION ALL should have been used
- Using BETWEEN for exclusive ranges
- Data type mismatch in predicates
- Properly quoting identifiers
- Using the correct number of arguments for functions
- Casting to the correct data type
- Using the proper columns for joins

CRITICAL - RESTAURANT_ID SCOPING VALIDATION:
This query MUST be scoped to restaurant_id = {restaurant_id}.

Check the following:
1. If the query touches these tables, it MUST include restaurant_id = {restaurant_id} filter:
   - restaurants
   - menus
   - orders
   - reviews
   - restaurant_hours

2. For queries with menu_items, verify the JOIN to menus includes the restaurant_id filter
3. For queries with order_items, verify the JOIN to orders includes the restaurant_id filter
4. NEVER allow queries that could access data from other restaurants

If the query is missing restaurant_id scoping:
- This is a CRITICAL ERROR that must be fixed
- Rewrite the query to include the proper restaurant_id = {restaurant_id} filter
- Add WHERE restaurant_id = {restaurant_id} or include it in existing WHERE clause with AND

If there are any mistakes (including missing restaurant_id scoping), rewrite the query.
If there are no mistakes, reproduce the original query exactly.

You will call the appropriate tool to execute the query after running this check.
"""


def check_query(state: AgentState):
    system_prompt = check_query_system_prompt_template.format(
        dialect=db.dialect, restaurant_id=state["restaurant_id"]
    )
    system_message = {
        "role": "system",
        "content": system_prompt,
    }

    # Generate an artificial user message to check
    tool_call = state["messages"][-1].tool_calls[0]  # type: ignore
    user_message = {"role": "user", "content": tool_call["args"]["query"]}
    llm_with_tools = llm.bind_tools([run_query_tool], tool_choice="any")
    response = llm_with_tools.invoke([system_message, user_message])
    response.id = state["messages"][-1].id

    return {"messages": [response]}


def should_continue(state: AgentState) -> Literal[END, "check_query"]:  # type: ignore
    messages = state["messages"]
    last_message = messages[-1]
    if not last_message.tool_calls:  # type: ignore
        return END
    else:
        return "check_query"


def get_sql_agent():
    builder = StateGraph(AgentState)
    builder.add_node(list_tables)
    builder.add_node(call_get_schema)
    builder.add_node(get_schema_node, "get_schema")  # type: ignore
    builder.add_node(generate_query)
    builder.add_node(check_query)
    builder.add_node(run_query_node, "run_query")  # type: ignore

    builder.add_edge(START, "list_tables")
    builder.add_edge("list_tables", "call_get_schema")
    builder.add_edge("call_get_schema", "get_schema")
    builder.add_edge("get_schema", "generate_query")
    builder.add_conditional_edges(
        "generate_query",
        should_continue,
    )
    builder.add_edge("check_query", "run_query")
    builder.add_edge("run_query", "generate_query")

    sql_agent = builder.compile()
    return sql_agent
