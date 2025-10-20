"""Multi-turn conversation evaluation script."""

import asyncio

import braintrust

from evaluations.datasets import load_multi_turn_dataset
from evaluations.scorers import score_conversation_coherence
from src.agents.support_agent import create_support_agent

# Create agent once
agent = create_support_agent()


async def eval_multi_turn_case(case: dict) -> dict:
    """Evaluate a multi-turn conversation."""
    restaurant_id = case["restaurant_id"]
    turns_data = case["turns"]

    messages = []
    turn_results = []

    for turn in turns_data:
        # Build message with restaurant context
        message_with_context = f"[Restaurant ID: {restaurant_id}]\n\n{turn['user']}"

        # Add user message to history
        messages.append({"role": "user", "content": message_with_context})

        # Invoke agent
        result = await agent.ainvoke({"messages": messages})

        # Extract response
        final_message = result["messages"][-1]["content"]

        # Record turn
        turn_results.append(f"User: {turn['user']}")
        turn_results.append(f"Agent: {final_message}")

        # Update message history with assistant response
        messages.append({"role": "assistant", "content": final_message})

    return {"turns": turn_results}


async def main():
    """Run multi-turn conversation evaluation."""
    dataset = load_multi_turn_dataset()

    await braintrust.Eval(
        "Multi-Turn Coherence",
        data=dataset,
        task=eval_multi_turn_case,
        scores=[score_conversation_coherence],
        metadata={"approach": "deep_agents"}
    )

    print(f"✅ Evaluated {len(dataset)} multi-turn conversations")


if __name__ == "__main__":
    asyncio.run(main())
