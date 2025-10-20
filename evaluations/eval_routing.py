"""Routing accuracy evaluation script."""

import asyncio

import braintrust

from approaches.distributed.services import handle_support_request
from evaluations.datasets import load_routing_dataset
from evaluations.scorers import score_routing_accuracy
from shared.models import ConversationRequest


async def eval_routing_case(case: dict) -> dict:
    """Evaluate a single routing test case."""
    request = ConversationRequest(
        restaurant_id=1,  # Default restaurant for routing tests
        message=case["input"],
        conversation_history=[]
    )

    response = await handle_support_request(request)

    return {
        "agent_type": response.agent_type,
        "message": response.message,
        "requires_handoff": response.requires_handoff
    }


async def main():
    """Run routing accuracy evaluation."""
    dataset = load_routing_dataset()

    await braintrust.Eval(
        "Routing Accuracy",
        data=dataset,
        task=eval_routing_case,
        scores=[score_routing_accuracy],
        metadata={"approach": "distributed"}
    )

    print(f"✅ Evaluated {len(dataset)} routing cases")


if __name__ == "__main__":
    asyncio.run(main())
