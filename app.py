import uuid
from langgraph.types import Command
from agents import run_agent
from graph import graph

while True:
    msg = input("\nCustomer (or 'quit'): ").strip()

    if msg.lower() == "quit":
        print("Thank you for visiting our bakery!")
        break

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        }
    }

    try:
        result = run_agent(msg, config)

        if "reply" in result:
            print("Bot:", result["reply"])
            continue

        if "__interrupt__" in result:
            order = result["__interrupt__"][0].value["order"]

            print(
                f"\nOWNER, approve? "
                f"{order['name']} · "
                f"{order['qty']} x {order['item']} · "
                f"{order['date']} · "
                f"eggless={order['eggless']} · "
                f"Rs {order['total']}"
            )

            answer = input("yes / no: ").strip()

            result = graph.invoke(
                Command(resume=answer),
                config
            )

        print("Bot:", result["reply"])

    except Exception as e:
        print("Bot: Sorry, I couldn't process that request.")
        print("Error:", e)