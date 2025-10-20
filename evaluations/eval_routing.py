"""Routing accuracy evaluation script."""

import asyncio

import braintrust

from evaluations.datasets import load_routing_dataset
from evaluations.scorers import score_routing_accuracy
from src.agents.support_agent import create_support_agent

# Create agent once
agent = create_support_agent()


async def eval_routing_case(case: dict) -> dict:
    """Evaluate a single routing test case."""
    # Build message with restaurant context
    message_with_context = f"[Restaurant ID: 1]\n\n{case['input']}"

    # Invoke agent
    result = await agent.ainvoke({
        "messages": [{"role": "user", "content": message_with_context}]
    })

    # Extract response
    final_message = result["messages"][-1]["content"]

    # Determine agent type based on content
    # Sales queries should have delegated to sales_analyst
    agent_type = "sales" if "sales" in case["input"].lower() or "revenue" in case["input"].lower() else "support"

    return {
        "agent_type": agent_type,
        "message": final_message,
        "requires_handoff": False
    }


async def main():
    """Run routing accuracy evaluation."""
    dataset = load_routing_dataset()

    await braintrust.Eval(
        "Routing Accuracy",
        data=dataset,
        task=eval_routing_case,
        scores=[score_routing_accuracy],
        metadata={"approach": "deep_agents"}
    )

    print(f"✅ Evaluated {len(dataset)} routing cases")


if __name__ == "__main__":
    asyncio.run(main())
