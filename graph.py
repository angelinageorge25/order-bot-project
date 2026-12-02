
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from tools import llm, MENU, save_order


class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(ge=1)
    date: str
    eggless: bool = False


class BakeryState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str


extractor = llm.with_structured_output(Order)


def is_greeting(message: str) -> bool:
    greetings = [
        "hello", "hi", "hey",
        "good morning", "good afternoon",
        "good evening"
    ]
    return message.strip().lower() in greetings


def sales(state: BakeryState) -> dict:
    message = state["message"]

    if is_greeting(message):
        return {
            "reply": (
                "Hello! Welcome to our bakery. "
                "We offer plum cake, chocolate cake, and cupcakes. "
                "What would you like to order?"
            )
        }

    try:
        order = extractor.invoke(message)

        return {
            "order": {
                **order.model_dump(),
                "total": MENU[order.item] * order.qty
            }
        }

    except Exception:
        return {
            "reply": (
                "Sorry, I couldn't process that order. "
                "We offer only plum cake, chocolate cake, and cupcakes. "
                "Please provide a valid menu item, quantity, and pickup date."
            )
        }


def owner_approval(state: BakeryState) -> dict:
    decision = interrupt({
        "question": "Approve this order?",
        "order": state["order"]
    })

    return {
        "approved": str(decision).strip().lower() in ("yes", "y")
    }


def operations(state: BakeryState) -> dict:
    order = state["order"]

    saved = save_order(order)

    if not saved:
        return {
            "reply": (
                f"This order for {order['name']} is already recorded. "
                "No duplicate order was added."
            )
        }

    return {
        "reply": (
            f"Confirmed, {order['name']}! "
            f"{order['qty']} x {order['item']} for {order['date']}. "
            f"Total: Rs {order['total']}."
        )
    }


def decline(state: BakeryState) -> dict:
    return {
        "reply": "Sorry, the owner did not approve this order."
    }


def after_sales(state: BakeryState) -> str:
    if "reply" in state:
        return "finish"

    return "approval"


def after_approval(state: BakeryState) -> str:
    if state["approved"]:
        return "operations"

    return "decline"


builder = StateGraph(BakeryState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")

builder.add_conditional_edges(
    "sales",
    after_sales,
    {
        "finish": END,
        "approval": "owner_approval"
    }
)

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
