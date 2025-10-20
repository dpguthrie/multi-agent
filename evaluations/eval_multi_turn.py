"""Multi-turn conversation evaluation script."""

import asyncio

import braintrust

from approaches.langgraph.handler import handle_conversation
from evaluations.datasets import load_multi_turn_dataset
from evaluations.scorers import score_conversation_coherence
from shared.models import ConversationRequest, Message


async def eval_multi_turn_case(case: dict) -> dict:
    """Evaluate a multi-turn conversation."""
    restaurant_id = case["restaurant_id"]
    turns_data = case["turns"]

    conversation_history = []
    turn_results = []

    for turn in turns_data:
        request = ConversationRequest(
            restaurant_id=restaurant_id,
            message=turn["user"],
            conversation_history=conversation_history
        )

        response = await handle_conversation(request)

        # Record turn
        turn_results.append(f"User: {turn['user']}")
        turn_results.append(f"Agent ({response.agent_type}): {response.message}")

        # Update history
        conversation_history.append(Message(role="user", content=turn["user"]))
        conversation_history.append(Message(
            role="assistant",
            content=response.message
        ))

    return {"turns": turn_results}


async def main():
    """Run multi-turn conversation evaluation."""
    dataset = load_multi_turn_dataset()

    await braintrust.Eval(
        "Multi-Turn Coherence",
        data=dataset,
        task=eval_multi_turn_case,
        scores=[score_conversation_coherence],
        metadata={"approach": "langgraph"}
    )

    print(f"✅ Evaluated {len(dataset)} multi-turn conversations")


if __name__ == "__main__":
    asyncio.run(main())
