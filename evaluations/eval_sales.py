"""Sales accuracy evaluation script."""

import asyncio

import braintrust

from approaches.distributed.services import handle_sales_request
from evaluations.datasets import load_sales_accuracy_dataset
from evaluations.scorers import score_sales_data_quality
from shared.models import ConversationRequest


async def eval_sales_case(case: dict) -> str:
    """Evaluate a single sales accuracy test case."""
    request = ConversationRequest(
        restaurant_id=case["restaurant_id"],
        message=case["input"],
        conversation_history=[]
    )

    response = await handle_sales_request(request, parent_trace_id=None)

    return response.message


async def main():
    """Run sales accuracy evaluation."""
    dataset = load_sales_accuracy_dataset()

    await braintrust.Eval(
        "Sales Data Quality",
        data=dataset,
        task=eval_sales_case,
        scores=[score_sales_data_quality],
        metadata={"approach": "distributed"}
    )

    print(f"✅ Evaluated {len(dataset)} sales cases")


if __name__ == "__main__":
    asyncio.run(main())
