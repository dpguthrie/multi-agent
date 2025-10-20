"""Sales accuracy evaluation script."""

import asyncio

import braintrust

from evaluations.datasets import load_sales_accuracy_dataset
from evaluations.scorers import score_sales_data_quality
from src.agents.support_agent import create_support_agent

# Create agent once
agent = create_support_agent()


async def eval_sales_case(case: dict) -> str:
    """Evaluate a single sales accuracy test case."""
    # Build message with restaurant context
    message_with_context = f"[Restaurant ID: {case['restaurant_id']}]\n\n{case['input']}"

    # Invoke agent
    result = await agent.ainvoke({
        "messages": [{"role": "user", "content": message_with_context}]
    })

    # Extract response
    final_message = result["messages"][-1]["content"]

    return final_message


async def main():
    """Run sales accuracy evaluation."""
    dataset = load_sales_accuracy_dataset()

    await braintrust.Eval(
        "Sales Data Quality",
        data=dataset,
        task=eval_sales_case,
        scores=[score_sales_data_quality],
        metadata={"approach": "deep_agents"}
    )

    print(f"✅ Evaluated {len(dataset)} sales cases")


if __name__ == "__main__":
    asyncio.run(main())
