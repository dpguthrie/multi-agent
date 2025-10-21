"""FastAPI application for multi-agent demo."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage

from shared.models import ConversationRequest
from src.agents.faq import faq_agent

app = FastAPI(
    title="DoorDash Multi-Agent Demo",
    description="Multi-agent system with FAQ agent",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/v1/faq")
async def faq_endpoint(request: ConversationRequest):
    """
    FAQ agent endpoint - searches DoorDash help and synthesizes answers.

    Returns comprehensive answers with source citations from help articles.
    """
    # Convert to LangChain messages
    messages = [HumanMessage(content=request.message)]

    # Invoke FAQ agent
    result = faq_agent.invoke({"messages": messages})

    # Extract final response
    final_message = result["messages"][-1]

    return {
        "agent": "faq",
        "response": final_message.content,
        "data": {},
        "requires_handoff": False,
        "conversation_history": [
            {"role": "user", "content": request.message},
            {"role": "assistant", "content": final_message.content}
        ]
    }


if __name__ == "__main__":
    import uvicorn

    from shared.config import get_settings

    settings = get_settings()
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
