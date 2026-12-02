
import uuid
from langgraph.types import Command
from graph import graph

while True:
    msg = input("\nCustomer (or 'quit'): ").strip()

    if msg.lower() == "quit":
        break

    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    try:
        result = graph.invoke({"message": msg}, config)

        if "reply" in result:
            print("Bot:", result["reply"])
            continue

        if "__interrupt__" in result:
            order = result["__interrupt__"][0].value["order"]

            print(
                f"OWNER, approve? {order['name']} · "
                f"{order['qty']} x {order['item']} · "
                f"{order['date']} · eggless={order['eggless']} · "
                f"Rs {order['total']}"
            )

            answer = input("yes / no: ")

            result = graph.invoke(Command(resume=answer), config)

        print("Bot:", result["reply"])

    except Exception as e:
        print("Bot: Sorry, I couldn't read that order.")
        print("Error:", e)
