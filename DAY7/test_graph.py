
import uuid
import csv
import os

from langgraph.types import Command
from graph import graph


DATA_CSV = "tests.csv"


def row_count():

    if not os.path.exists(DATA_CSV):
        return 0

    with open(DATA_CSV, encoding="utf-8") as f:
        return sum(1 for _ in csv.DictReader(f))


def invoke_with_approval(message, owner_answer):

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        }
    }

    result = graph.invoke(
        {"message": message},
        config
    )

    if "__interrupt__" in result:

        payload = result["__interrupt__"][0].value
        order = payload["order"]

        print("  [INTERRUPT] Owner approval required")

        print(
            f"  {order['name']} | "
            f"{order['no_of_pages']} pages | "
            f"{order['print_type']} | "
            f"Rs {order['total']}"
        )

        print(f"  Owner decision: {owner_answer}")

        result = graph.invoke(
            Command(resume=owner_answer),
            config
        )

    return result
