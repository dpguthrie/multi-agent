"""Script to generate dummy chat data by sending questions to the chat API."""

import json
import requests
import time
from typing import Dict, Any

# API configuration
API_URL = "http://localhost:8000/api/chat"
RESTAURANT_ID = 1

# 20 different questions for testing
QUESTIONS = [
    "What were my total sales last week?",
    "How many orders did I receive yesterday?",
    "What's my best-selling item this month?",
    "Can you show me my sales trend for the past 30 days?",
    "What are my business hours?",
    "How do I update my menu prices?",
    "What's the commission structure for DoorDash?",
    "How can I pause my store temporarily?",
    "What are the most popular items in my category?",
    "How do I handle a customer refund request?",
    "What's my average order value this week?",
    "Can you explain how DoorDash promotions work?",
    "How do I add a new menu item?",
    "What are my busiest hours of operation?",
    "How can I improve my merchant rating?",
    "What's my revenue for the current month?",
    "How do I contact DoorDash support for urgent issues?",
    "Can you show me my order volume compared to last month?",
    "What are the delivery fees customers pay?",
    "How do I set up special hours for holidays?",
]


def send_question(question: str, restaurant_id: int = RESTAURANT_ID) -> Dict[str, Any]:
    """
    Send a question to the chat API and return the response.

    Args:
        question: The question to send
        restaurant_id: The restaurant ID to use

    Returns:
        Dictionary with the response details
    """
    payload = {
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "restaurant_id": restaurant_id
    }

    try:
        print(f"\n{'='*80}")
        print(f"Question {QUESTIONS.index(question) + 1}/{len(QUESTIONS)}: {question}")
        print(f"{'='*80}")

        response = requests.post(
            API_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            stream=True,
            timeout=60
        )

        response.raise_for_status()

        # Collect the streaming response
        full_response = ""
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data: '):
                    data_str = line_str[6:]  # Remove 'data: ' prefix
                    if data_str == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        if data.get('type') == 'text-delta':
                            full_response += data.get('delta', '')
                    except json.JSONDecodeError:
                        pass

        print(f"\nResponse preview: {full_response[:200]}...")
        print(f"✓ Success (Response length: {len(full_response)} chars)")

        return {
            "question": question,
            "status": "success",
            "response_length": len(full_response),
            "response_preview": full_response[:200]
        }

    except requests.exceptions.RequestException as e:
        print(f"✗ Error: {str(e)}")
        return {
            "question": question,
            "status": "error",
            "error": str(e)
        }


def main():
    """Run the dummy data generation script."""
    print("="*80)
    print("DoorDash Chat API - Dummy Data Generator")
    print("="*80)
    print(f"\nAPI URL: {API_URL}")
    print(f"Restaurant ID: {RESTAURANT_ID}")
    print(f"Total Questions: {len(QUESTIONS)}")
    print(f"\nStarting in 3 seconds...")
    time.sleep(3)

    results = []
    successful = 0
    failed = 0

    for i, question in enumerate(QUESTIONS, 1):
        result = send_question(question)
        results.append(result)

        if result["status"] == "success":
            successful += 1
        else:
            failed += 1

        # Add a small delay between requests to avoid overwhelming the server
        if i < len(QUESTIONS):
            print("\nWaiting 2 seconds before next request...")
            time.sleep(2)

    # Print summary
    print(f"\n\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    print(f"Total Questions Sent: {len(QUESTIONS)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"{'='*80}\n")

    # Save results to a file
    output_file = "dummy_data_results.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    main()
