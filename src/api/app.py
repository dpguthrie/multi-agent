"""FastAPI application for DoorDash merchant support."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.agents.support_agent import create_support_agent
from src.config.settings import get_settings
from src.database.operations import get_all_restaurants, init_database
from src.models.schemas import AgentResponse, ConversationRequest, Message

settings = get_settings()

app = FastAPI(
    title="DoorDash Merchant Support",
    description="Multi-agent support system using Deep Agents framework",
    version="2.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create support agent once at startup
support_agent = create_support_agent()


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/api/v1/chat", response_model=AgentResponse)
async def chat(request: ConversationRequest):
    """
    Main chat endpoint using deep agents.

    The support agent handles routing to subagents internally.
    """
    # Build message history
    messages = [
        {"role": msg.role, "content": msg.content}
        for msg in request.conversation_history
    ]

    # Add current message with restaurant context
    messages.append(
        {
            "role": "user",
            "content": f"[Restaurant ID: {request.restaurant_id}]\n\n{request.message}",
        }
    )

    # Invoke agent
    result = await support_agent.ainvoke({"messages": messages})

    # Extract response
    final_message = result["messages"][-1]["content"]

    # Build updated conversation history
    updated_history = request.conversation_history + [
        Message(role="user", content=request.message),
        Message(role="assistant", content=final_message),
    ]

    return AgentResponse(
        message=final_message,
        agent_type="support",
        conversation_history=updated_history,
    )


@app.get("/api/v1/restaurants")
async def list_restaurants():
    """List all restaurants."""
    restaurants = get_all_restaurants()
    return {"restaurants": restaurants}


@app.post("/api/v1/seed-data")
async def seed_data():
    """Seed database with sample data."""
    from data.seed_data import main as seed_main

    init_database()
    seed_main()
    return {"status": "success", "message": "Database seeded"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
