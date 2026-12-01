
import csv
import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv, find_dotenv


load_dotenv(find_dotenv(), override=True)
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_retries=3
)


DATA_CSV = "tests.csv"

ORDER_FIELDS = [
    "name",
    "no_of_pages",
    "print_type",
    "paper_size",
    "both_side",
    "pickup_date",
    "unit_price",
    "total",
    "notes"
]


def calculate_order_totals(
    print_type: str,
    no_of_pages: int,
    both_side: bool
) -> dict:

    print_type = print_type.strip().lower()

    if no_of_pages < 1:
        raise ValueError("Number of pages must be at least 1.")

    if print_type == "color":
        unit_price = 10

    elif print_type == "black and white":
        unit_price = 2 if both_side else 1

    else:
        raise ValueError("Unsupported printing type.")

    total = no_of_pages * unit_price

    return {
        "unit_price": unit_price,
        "total": total
    }


def save_order(order: dict):

    is_new = not os.path.exists(DATA_CSV)

    with open(
        DATA_CSV,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=ORDER_FIELDS
        )

        if is_new:
            writer.writeheader()

        writer.writerow({
            field: order.get(field, "")
            for field in ORDER_FIELDS
        })

    print("Order successfully saved to tests.csv.")
