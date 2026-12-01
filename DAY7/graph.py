
from typing import Literal, Optional
from typing_extensions import TypedDict

from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import llm, calculate_order_totals, save_order


# --------------------------------------------------
# PYDANTIC MODEL
# --------------------------------------------------

class PrintOrder(BaseModel):

    name: str = Field(
        description="Customer's name"
    )

    no_of_pages: int = Field(
        description="Number of pages",
        ge=1
    )

    print_type: Literal[
        "black and white",
        "color"
    ] = Field(
        description="Printing type"
    )

    paper_size: Literal[
        "A4", "A3", "A5"
    ] = Field(
        description="Paper size"
    )

    both_side: bool = Field(
        description="True for both-side printing, false otherwise"
    )

    pickup_date: str = Field(
        description="Requested pickup date"
    )

    notes: Optional[str] = Field(
        default=None,
        description="Additional instructions"
    )


# --------------------------------------------------
# SHARED STATE
# --------------------------------------------------

class PrintSmartState(TypedDict, total=False):

    message: str
    order: dict
    approved: bool
    reply: str


extractor = llm.with_structured_output(PrintOrder)


# --------------------------------------------------
# NODE 1: SALES
# --------------------------------------------------

def sales(state: PrintSmartState) -> dict:

    order = extractor.invoke(state["message"])

    totals = calculate_order_totals(
        order.print_type,
        order.no_of_pages,
        order.both_side
    )

    return {
        "order": {
            **order.model_dump(),
            "notes": order.notes or "",
            **totals
        }
    }


# --------------------------------------------------
# NODE 2: OWNER APPROVAL
# --------------------------------------------------

def owner_approval(state: PrintSmartState) -> dict:

    decision = interrupt({
        "question": "Approve this PrintSmart order?",
        "order": state["order"]
    })

    return {
        "approved": str(decision).strip().lower()
        in ("yes", "y")
    }


# --------------------------------------------------
# NODE 3: OPERATIONS
# --------------------------------------------------

def operations(state: PrintSmartState) -> dict:

    order = state["order"]

    save_order(order)

    return {
        "reply": (
            f"Your printing order is confirmed, "
            f"{order['name']}! "
            f"{order['no_of_pages']} pages of "
            f"{order['print_type']} printing "
            f"({order['paper_size']}). "
            f"Pickup date: {order['pickup_date']}. "
            f"Total amount: Rs {order['total']:.2f}."
        )
    }


# --------------------------------------------------
# NODE 4: DECLINE
# --------------------------------------------------

def decline(state: PrintSmartState) -> dict:

    return {
        "reply": (
            "Sorry, your printing order has not been "
            "confirmed. Please contact the shop."
        )
    }


# --------------------------------------------------
# CONDITIONAL ROUTING
# --------------------------------------------------

def after_approval(state: PrintSmartState) -> str:

    return (
        "operations"
        if state.get("approved")
        else "decline"
    )


# --------------------------------------------------
# GRAPH CONSTRUCTION
# --------------------------------------------------

builder = StateGraph(PrintSmartState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)
builder.add_edge("decline", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)
