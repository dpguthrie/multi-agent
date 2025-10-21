"""FastAPI application for multi-agent demo."""

from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware

from langchain_core.messages import HumanMessage

from approaches.distributed.services import handle_sales_request, handle_support_request
from approaches.langgraph.handler import handle_conversation
from data.seed_data import main as seed_main
from shared.database import get_all_restaurants, init_database
from shared.models import AgentResponse, ConversationRequest
from src.agents.faq import faq_agent

app = FastAPI(
    title="DoorDash Multi-Agent Demo",
    description="Multi-agent system with LangGraph and distributed approaches",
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


@app.post("/api/v1/langgraph/chat", response_model=AgentResponse)
async def langgraph_chat(request: ConversationRequest):
    """
    LangGraph unified orchestration approach.

    Single endpoint that routes between agents internally using state machine.
    """
    return await handle_conversation(request)


@app.post("/api/v1/distributed/support", response_model=AgentResponse)
async def distributed_support(request: ConversationRequest):
    """
    Distributed approach - Support agent entry point.

    Classifies intent and indicates if sales agent handoff needed.
    """
    return await handle_support_request(request)


@app.post("/api/v1/distributed/sales", response_model=AgentResponse)
async def distributed_sales(
    request: ConversationRequest,
    x_trace_id: str | None = Header(None, alias="X-Trace-ID")
):
    """
    Distributed approach - Sales agent endpoint.

    Accepts X-Trace-ID header for distributed tracing.
    """
    return await handle_sales_request(request, parent_trace_id=x_trace_id)


@app.post("/api/v1/seed-data")
async def seed_data():
    """Seed database with sample data."""
    init_database()
    seed_main()
    return {"status": "success", "message": "Database seeded"}


@app.get("/api/v1/restaurants")
async def list_restaurants():
    """List all restaurants."""
    restaurants = get_all_restaurants()
    return {"restaurants": restaurants}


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
