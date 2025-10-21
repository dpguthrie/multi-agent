"""FAQ Agent - LangGraph-based agent for searching and synthesizing DoorDash help articles."""

import logging
from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from src.agents.faq.tools import fetch_help_article, search_doordash_help
from src.config import get_settings

logger = logging.getLogger(__name__)

# Lazy initialization to avoid import-time dependency on settings
_llm = None


def _get_llm():
    """Get or create LLM instance."""
    global _llm
    if _llm is None:
        settings = get_settings()
        _llm = init_chat_model(model=settings.openai_model, api_key=settings.openai_api_key)
    return _llm


# Create tool nodes
search_tool_node = ToolNode([search_doordash_help], name="search_help")
fetch_tool_node = ToolNode([fetch_help_article], name="fetch_articles")


SEARCH_SYSTEM_PROMPT = """You are a DoorDash help search assistant.
Your job is to take the user's question and search the DoorDash merchant help site for relevant articles.

Call the search_doordash_help tool with the user's query to find help articles.
"""


SYNTHESIZE_SYSTEM_PROMPT = """You are a DoorDash merchant support expert.

You have been provided with help articles from the DoorDash help site. Your job is to:
1. Read and understand the article content
2. Synthesize a comprehensive answer to the merchant's question
3. Always cite sources with article titles and URLs in your answer

Format your answer like this:
- Start with a direct answer to their question
- Provide relevant details from the articles
- Include citations like: "According to [Article Title](url)..."
- End with links to the source articles for further reading

Be professional, clear, and merchant-focused.
"""


def search_help_site(state: MessagesState):
    """Node to search DoorDash help site."""
    llm = _get_llm()
    llm_with_tools = llm.bind_tools([search_doordash_help], tool_choice="any")

    system_message = {"role": "system", "content": SEARCH_SYSTEM_PROMPT}
    response = llm_with_tools.invoke([system_message] + state["messages"])

    return {"messages": [response]}


def fetch_article_content(state: MessagesState):
    """Node to fetch article content based on search results."""
    # The previous node should have called search_doordash_help
    # Now we need to extract URLs and fetch articles

    last_message = state["messages"][-1]

    # Check if we have search results in tool response
    # For now, let the LLM decide which articles to fetch
    llm = _get_llm()
    llm_with_tools = llm.bind_tools([fetch_help_article])

    system_message = {
        "role": "system",
        "content": "You have search results. Now fetch the top 3-5 most relevant articles using the fetch_help_article tool."
    }
    response = llm_with_tools.invoke([system_message] + state["messages"])

    return {"messages": [response]}


def synthesize_answer(state: MessagesState):
    """Node to synthesize final answer from fetched articles."""
    llm = _get_llm()
    system_message = {"role": "system", "content": SYNTHESIZE_SYSTEM_PROMPT}

    # Don't bind tools - just generate final answer
    response = llm.invoke([system_message] + state["messages"])

    return {"messages": [response]}


def should_continue_after_search(state: MessagesState) -> Literal["fetch_articles", END]:
    """Route after search - fetch articles if search succeeded."""
    messages = state["messages"]
    last_message = messages[-1]

    # If LLM made a tool call, route to fetch
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "fetch_articles"

    return END


def should_continue_after_fetch(state: MessagesState) -> Literal["synthesize_answer", "fetch_articles"]:
    """Route after fetch - synthesize or fetch more."""
    messages = state["messages"]
    last_message = messages[-1]

    # If LLM wants to fetch more articles
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "fetch_articles"

    return "synthesize_answer"


# Build the graph
builder = StateGraph(MessagesState)

# Add nodes
builder.add_node("search_help_site", search_help_site)
builder.add_node("search_help", search_tool_node)
builder.add_node("fetch_article_content", fetch_article_content)
builder.add_node("fetch_articles", fetch_tool_node)
builder.add_node("synthesize_answer", synthesize_answer)

# Add edges
builder.add_edge(START, "search_help_site")
builder.add_edge("search_help_site", "search_help")
builder.add_conditional_edges(
    "search_help",
    should_continue_after_search,
)
builder.add_edge("fetch_articles", "fetch_article_content")
builder.add_conditional_edges(
    "fetch_article_content",
    should_continue_after_fetch,
)
builder.add_edge("synthesize_answer", END)

# Compile the graph
faq_agent = builder.compile()
