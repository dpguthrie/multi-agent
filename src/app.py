"""FastAPI application for serving the DoorDash Deep Agent."""

import json
import logging

from braintrust import init_logger
from braintrust_langchain import set_global_handler
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from src.agents.deep_agent import get_deep_agent
from src.config import get_settings
from src.tracing import ImprovedBraintrustCallbackHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="DoorDash Multi-Agent API",
    description="API for DoorDash merchant support using LangGraph agents",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the deep agent (lazy loading on first request)
_deep_agent = None


def get_agent():
    """Get or create the deep agent instance."""
    global _deep_agent
    if _deep_agent is None:
        logger.info("Initializing deep agent...")
        _deep_agent = get_deep_agent()
        logger.info("Deep agent initialized successfully")
    return _deep_agent


# Request/Response Models
class VercelMessagePart(BaseModel):
    """Message part for multimodal messages."""

    type: str = Field(default="text")
    text: str = Field(default="")


class VercelMessage(BaseModel):
    """Message format compatible with Vercel AI SDK."""

    role: str = Field(..., description="Message role: 'user', 'assistant', or 'system'")
    content: str | None = Field(default=None, description="Message content (simple format)")
    parts: list[VercelMessagePart] | None = Field(
        default=None, description="Message parts (multimodal format)"
    )

    def get_content(self) -> str:
        """Extract text content from either format."""
        if self.content:
            return self.content
        elif self.parts:
            # Combine all text parts
            return " ".join(part.text for part in self.parts if part.type == "text")
        return ""


class VercelChatRequest(BaseModel):
    """Request model compatible with Vercel AI SDK useChat hook."""

    messages: list[VercelMessage] = Field(..., description="Chat history")
    restaurant_id: int = Field(default=1, description="Restaurant ID for scoping queries")


def stream_response(messages: list[dict], restaurant_id: int):
    """
    Generator that wraps agent.invoke() and yields Data Stream Protocol events.

    This makes useChat happy without needing true token-by-token streaming.
    """

    settings = get_settings()
    bt_logger = init_logger(settings.project_name, api_key=settings.braintrust_api_key)
    set_global_handler(ImprovedBraintrustCallbackHandler(logger=bt_logger))

    try:
        # Get agent and invoke (sync - keeps Braintrust tracing working)
        agent = get_agent()
        result = agent.invoke(
            {
                "messages": messages,
                "restaurant_id": restaurant_id,
            }
        )

        # Extract the answer
        final_message = result["messages"][-1]
        answer = final_message.content if hasattr(final_message, "content") else str(final_message)

        logger.info(f"Chat completed, answer length: {len(answer)}")

        # Yield in Data Stream Protocol format
        message_id = "msg_0"

        # Start the text stream
        yield f"data: {json.dumps({'type': 'text-start', 'id': message_id})}\n\n"

        # Send the complete answer as one delta (not token-by-token, but that's fine)
        yield f"data: {json.dumps({'type': 'text-delta', 'id': message_id, 'delta': answer})}\n\n"

        # End the text stream
        yield f"data: {json.dumps({'type': 'text-end', 'id': message_id})}\n\n"

        # Send finish event
        yield f"data: {json.dumps({'type': 'finish'})}\n\n"

        # Send DONE marker
        yield "data: [DONE]\n\n"

    except Exception as e:
        logger.error(f"Error processing chat request: {e}", exc_info=True)
        yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
        yield "data: [DONE]\n\n"


# Health check endpoint
@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "doordash-multi-agent"}


# ONE endpoint - sync invoke with Data Stream Protocol format
@app.post("/api/chat")
def chat(request: VercelChatRequest):
    """
    Chat endpoint compatible with Vercel AI SDK useChat hook.

    Uses sync agent.invoke() for full Braintrust tracing,
    then wraps response in Data Stream Protocol format.
    """
    try:
        logger.info(f"Received chat request with {len(request.messages)} messages")

        # Convert Vercel messages to agent format
        agent_messages = [
            {"role": msg.role, "content": msg.get_content()} for msg in request.messages
        ]

        # Return streaming response in Data Stream Protocol format
        return StreamingResponse(
            stream_response(agent_messages, request.restaurant_id),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    except Exception as e:
        logger.error(f"Error processing chat request: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.app:app", host="0.0.0.0", port=8000, reload=True, log_level="info")
