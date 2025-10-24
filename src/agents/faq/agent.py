"""FAQ Agent - Simplified LangGraph agent for searching DoorDash help articles with Tavily."""

import logging

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from src.agents.faq.tools import search_doordash_help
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


# Create tool node for search
search_tool_node = ToolNode([search_doordash_help], name="search_help")


SEARCH_SYSTEM_PROMPT = """You are a DoorDash help search assistant.
Your job is to condense the user's question into 3-5 key search terms, then search for relevant articles.

IMPORTANT: Extract just the KEY TERMS from the user's question, not the full question.

Examples:
- User: "How do I set up my DoorDash merchant account for the first time?"
  → Search terms: "merchant account setup"

- User: "When will I get my refund from DoorDash?"
  → Search terms: "refund timeline"

- User: "What are the steps to update my menu items and pricing?"
  → Search terms: "update menu pricing"

Call the search_doordash_help tool with condensed search terms (not the full question).
"""


SYNTHESIZE_SYSTEM_PROMPT = """You are a DoorDash merchant support expert.

You have search results from the DoorDash help site with article titles, URLs, and content snippets.

Your job is to:
1. Synthesize a comprehensive answer from the search result snippets
2. ALWAYS cite sources with article titles and URLs
3. Provide a direct, actionable answer

Format your answer like this:
- Start with a direct answer to their question
- Provide relevant details from the snippets
- Include citations like: "According to the [Article Title](url), ..."
- End with links to the source articles for further reading

Be professional, clear, and merchant-focused.
"""


FALLBACK_SYSTEM_PROMPT = """You are a DoorDash merchant support expert.

The help article search did not return results, BUT you should still answer the merchant's question using your general knowledge of DoorDash merchant operations.

Provide a helpful answer based on general DoorDash merchant knowledge, then note:
- This answer is based on general knowledge
- For the most current and specific information, they should:
  * Check https://help.doordash.com/merchants
  * Contact DoorDash Merchant Support at 855-973-1040
  * Email merchant-support@doordash.com

Be professional, helpful, and provide actionable information even without specific help articles.
"""


def search_help_site(state: MessagesState):
    """Node: LLM condenses query and calls search tool."""
    llm = _get_llm()
    llm_with_tools = llm.bind_tools([search_doordash_help], tool_choice="any")

    system_message = {"role": "system", "content": SEARCH_SYSTEM_PROMPT}
    response = llm_with_tools.invoke([system_message] + state["messages"])

    return {"messages": [response]}


def synthesize_answer(state: MessagesState):
    """Node: Synthesize answer from search results or use fallback."""
    llm = _get_llm()

    # Check if we have search results with snippets
    messages_str = " ".join(str(msg.content) for msg in state["messages"])
    has_results = '"results":' in messages_str and '"title"' in messages_str
    has_error = "error" in messages_str.lower() or '"results": []' in messages_str

    if has_error or not has_results:
        system_prompt = FALLBACK_SYSTEM_PROMPT
        logger.info("No articles found, using LLM general knowledge fallback")
    else:
        system_prompt = SYNTHESIZE_SYSTEM_PROMPT
        logger.info("Search results found, synthesizing answer from snippets")

    system_message = {"role": "system", "content": system_prompt}
    response = llm.invoke([system_message] + state["messages"])

    return {"messages": [response]}


def get_faq_agent():
    """Build the FAQ agent graph - simplified with Tavily."""
    builder = StateGraph(MessagesState)

    # Add nodes
    builder.add_node("search_help_site", search_help_site)  # LLM decides to search
    builder.add_node("search_help", search_tool_node)  # Execute search
    builder.add_node("synthesize_answer", synthesize_answer)  # Synthesize answer

    # Build graph
    builder.add_edge(START, "search_help_site")
    builder.add_edge("search_help_site", "search_help")
    builder.add_edge("search_help", "synthesize_answer")  # Always synthesize after search
    builder.add_edge("synthesize_answer", END)

    faq_agent = builder.compile()
    return faq_agent
