
import logging

from typing import Literal
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt

from tools import (
    llm,
    MENU,
    get_price,
    is_open,
    search_faq,
    capture_order,
    save_order
)

log = logging.getLogger("team")


# ---------------- SALES AGENT ----------------

SALES_PROMPT = """
You are Sales & Support for Sweet Crumbs Home Bakery.

Your responsibilities:

1. Answer customer questions about prices, timings and policies.
2. Use get_price for prices.
3. Use is_open for opening hours.
4. Use search_faq for business policies.
5. Never invent business information.

ORDER HANDLING:

The following details are compulsory:
- Customer name
- Menu item
- Quantity
- Pickup date
- Eggless preference (yes or no)

Available items:
- plum cake
- chocolate cake
- cupcake

If the customer wants to order:
- Collect missing information by asking questions.
- Do not assume missing information.
- Calculate the price using get_price.
- Once ALL five details are available, call capture_order.
- Tell the customer the total.
- Explain that the order needs owner approval.

Never claim an order is confirmed before owner approval.

For general questions, respond normally without calling
an unnecessary order tool.

Keep responses under 60 words.
"""

sales_agent = create_agent(
    model=llm,
    tools=[
        get_price,
        is_open,
        search_faq,
        capture_order
    ],
    system_prompt=SALES_PROMPT
)


def sales(state: dict) -> dict:

    result = sales_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": state["message"]
            }
        ]
    })

    messages = result["messages"]

    reply = messages[-1].content

    update = {
        "reply": reply,
        "done": state.get("done", []) + ["sales"]
    }

    # Extract the order from the capture_order tool call
    for message in messages:

        if not hasattr(message, "tool_calls"):
            continue

        for call in message.tool_calls:

            if call["name"] == "capture_order":

                args = call["args"]

                order = {
                    "name": args["name"],
                    "item": args["item"],
                    "qty": args["qty"],
                    "date": args["date"],
                    "eggless": args["eggless"],
                    "total": MENU[args["item"]] * args["qty"]
                }

                update["order"] = order

                log.info("sales: complete order captured")

    return update


# ---------------- MARKETING AGENT ----------------

def marketing(state: dict) -> dict:

    post = llm.invoke([
        (
            "system",
            "You write short, warm Instagram posts for Sweet Crumbs Home Bakery. "
            "Keep under 40 words. Never invent prices or offers."
        ),
        ("human", state["message"])
    ]).content

    log.info("marketing: draft post written")

    return {
        "post": post,
        "reply": "Draft post for you to review:\n" + post,
        "done": state.get("done", []) + ["marketing"]
    }


# ---------------- OWNER APPROVAL ----------------

def owner_approval(state: dict) -> dict:

    decision = interrupt({
        "question": "Approve this order?",
        "order": state["order"]
    })

    approved = str(decision).strip().lower() in ("yes", "y")

    log.info("owner_approval: approved=%s", approved)

    return {
        "approved": approved
    }


# ---------------- OPERATIONS AGENT ----------------

def operations(state: dict) -> dict:

    order = state["order"]

    # Save only after owner approval
    save_order(order)

    invoice = (
        f"INVOICE - Sweet Crumbs Home Bakery\n"
        f"{order['name']} - {order['qty']} x {order['item']}"
        f"{' (eggless)' if order['eggless'] else ''}\n"
        f"Pickup: {order['date']}\n"
        f"Total: Rs {order['total']}"
    )

    log.info("operations: order saved")

    return {
        "invoice": invoice,
        "reply": f"Confirmed, {order['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"]
    }


# ---------------- DECLINE ORDER ----------------

def decline(state: dict) -> dict:

    log.info("decline: owner rejected order")

    return {
        "reply": (
            "Sorry, we can't confirm this order right now. "
            "The owner will contact you shortly."
        ),
        "done": state.get("done", []) + ["decline"]
    }
