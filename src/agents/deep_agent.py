from typing import Any, TypedDict

from deepagents.middleware.subagents import SubAgentMiddleware
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.runnables import Runnable, RunnableConfig, RunnableLambda

from src.agents.faq import get_faq_agent
from src.agents.sql import get_sql_agent
from src.agents.state import AgentState
from src.config import get_settings


class CompiledSubAgent(TypedDict):
    name: str
    description: str
    runnable: Runnable


def create_named_subagent_wrapper(subagent_name: str, subagent: Runnable) -> Runnable:
    """Wrap a subagent to add proper run_name for better Braintrust tracing.

    This adds a run_name and tags to the subagent invocation config, which helps
    Braintrust identify the specific subagent in traces instead of showing generic
    'tools' spans.
    """

    def invoke_with_name(
        state: dict[str, Any], config: RunnableConfig | None = None
    ) -> dict[str, Any]:
        # Create or update config with subagent name for better tracing
        config = config or {}
        config["run_name"] = subagent_name  # type: ignore
        config["tags"] = config.get("tags", []) + [f"subagent:{subagent_name}"]  # type: ignore
        return subagent.invoke(state, config)

    async def ainvoke_with_name(
        state: dict[str, Any], config: RunnableConfig | None = None
    ) -> dict[str, Any]:
        config = config or {}
        config["run_name"] = subagent_name  # type: ignore
        config["tags"] = config.get("tags", []) + [f"subagent:{subagent_name}"]  # type: ignore
        return await subagent.ainvoke(state, config)

    return RunnableLambda(invoke_with_name, ainvoke_with_name)


SUB_AGENTS = [
    CompiledSubAgent(
        name="SQL Agent",
        description=(
            "Database query agent for restaurant analytics and operational data. "
            "Use this agent when users ask about: sales, revenue, earnings, income, money, "
            "orders, order history, order status, order counts, transactions, "
            "menu items, menu pricing, dishes, food items, item names, "
            "reviews, ratings, customer feedback, review scores, "
            "operating hours, business hours, schedule, "
            "or any questions requiring specific numerical data, statistics, or reports "
            "about their restaurant's performance (e.g., 'total sales in October', "
            "'how many orders today', 'top selling items', 'average order value')."
        ),
        runnable=create_named_subagent_wrapper("SQL Agent", get_sql_agent()),
    ),
    CompiledSubAgent(
        name="FAQ Agent",
        description=(
            "DoorDash merchant support knowledge base search agent. "
            "Use this agent when users ask how-to questions or need help with: "
            "account setup, account management, profile settings, "
            "how to use features, platform features, app functionality, "
            "payment processing, payout schedules, payment methods, "
            "delivery logistics, driver issues, delivery settings, "
            "menu management instructions, updating menus, adding items, "
            "promotions, discounts, offers, marketing, "
            "policies, rules, guidelines, terms, best practices, "
            "troubleshooting, common issues, error messages, "
            "or general 'how do I...' and 'what is...' questions about using DoorDash. "
            "This agent searches help articles and documentation, not live data."
        ),
        runnable=create_named_subagent_wrapper("FAQ Agent", get_faq_agent()),
    ),
]

SYSTEM_PROMPT = """
You are a helpful DoorDash merchant support agent.
Your role is to help restaurant merchants with their questions and requests.

When in doubt, delegate to an agent, but only these agents below:
- SQL Agent: For querying restaurant data (sales, orders, menu items, reviews, etc.)
- FAQ Agent: For finding help articles and documentation about DoorDash features and policies

For simple greetings or chitchat, respond directly and warmly.
"""


def get_deep_agent():
    settings = get_settings()
    model = init_chat_model(model=settings.openai_model, api_key=settings.openai_api_key)

    # Manually construct middleware like create_deep_agent does
    deepagent_middleware = [
        SubAgentMiddleware(
            default_model=model,
            default_tools=None,
            subagents=SUB_AGENTS,  # type: ignore
            default_interrupt_on=None,
            general_purpose_agent=True,
        ),
    ]

    # Use create_agent with state_schema instead of create_deep_agent with context_schema
    base_agent_prompt = """
    In order to complete the objective that the user asks of you, you have access to
    a number of standard tools.
    """
    return create_agent(
        model,
        system_prompt=SYSTEM_PROMPT + "\n\n" + base_agent_prompt,
        tools=None,
        middleware=deepagent_middleware,
        state_schema=AgentState,  # type: ignore
    ).with_config({"recursion_limit": 1000})
