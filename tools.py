import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_retries=3
)

MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80
}

def save_order(order: dict, path: str = "data/orders.csv") -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    fieldnames = ["name", "item", "qty", "date", "eggless", "total"]

    if os.path.exists(path):
        with open(path, "r", newline="") as f:
            reader = csv.DictReader(f)
            for existing in reader:
                same_order = (
                    existing["name"].strip().lower() == order["name"].strip().lower()
                    and existing["item"].strip().lower() == order["item"].strip().lower()
                    and existing["qty"] == str(order["qty"])
                    and existing["date"].strip().lower() == order["date"].strip().lower()
                    and existing["eggless"].strip().lower() == str(order["eggless"]).lower()
                )

                if same_order:
                    print("This order is already saved.")
                    return

    is_new = not os.path.exists(path)

    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow(order)

    print("Order saved successfully.")
