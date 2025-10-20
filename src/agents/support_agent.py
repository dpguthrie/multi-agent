"""Support agent implementation using Deep Agents."""

from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI

from src.agents.subagents.sales_analyst import SALES_ANALYST_CONFIG
from src.config.settings import get_settings

SUPPORT_SYSTEM_PROMPT = """You are a helpful DoorDash merchant support agent.

Your role is to help restaurant merchants with their questions and requests.

For complex analytical queries that require multiple pieces of data:
1. Use write_todos to break down the request into discrete steps
2. Track your progress as you complete each step
3. Use the task tool to delegate specialized work to the sales analyst
4. Synthesize the results into clear, actionable insights

For simple, single-question queries:
- Delegate directly to the sales analyst using the task tool without creating todos

Always be professional, concise, and focus on providing value to the merchant."""


def create_support_agent():
    """Create the main support agent with deep agents framework."""
    settings = get_settings()

    return create_deep_agent(
        model=ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_mini_model,
            temperature=0,
        ),
        system_prompt=SUPPORT_SYSTEM_PROMPT,
        tools=[],  # No direct tools, only subagents
        subagents=[SALES_ANALYST_CONFIG],
        use_longterm_memory=False,
    )
