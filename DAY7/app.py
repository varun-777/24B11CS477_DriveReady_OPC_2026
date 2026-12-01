
import uuid
from langgraph.types import Command
from graph import graph


def run():

    print("=" * 55)
    print("       PrintSmart - Printing Order System")
    print("=" * 55)

    print("Type 'quit' to exit.\n")

    while True:

        msg = input("Customer: ").strip()

        if msg.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4())
            }
        }

        try:

            result = graph.invoke(
                {"message": msg},
                config
            )

            if "__interrupt__" in result:

                payload = result["__interrupt__"][0].value
                order = payload["order"]

                print("\n" + "=" * 55)
                print("          OWNER APPROVAL REQUIRED")
                print("=" * 55)

                print(f"Customer       : {order['name']}")
                print(f"Pages          : {order['no_of_pages']}")
                print(f"Print type     : {order['print_type']}")
                print(f"Paper size     : {order['paper_size']}")
                print(f"Both sides     : {order['both_side']}")
                print(f"Pickup date    : {order['pickup_date']}")
                print(f"Unit price     : Rs {order['unit_price']}")
                print(f"Total          : Rs {order['total']:.2f}")

                print("=" * 55)

                while True:

                    answer = input(
                        "Approve order? (yes/no): "
                    ).strip().lower()

                    if answer in ("yes", "y", "no", "n"):
                        break

                    print("Please enter yes or no.")

                result = graph.invoke(
                    Command(resume=answer),
                    config
                )

            print(f"\nPrintSmart: {result['reply']}\n")

        except Exception as exc:

            print("\nPrintSmart: Could not process your order.")
            print(f"Error: {exc}\n")


if __name__ == "__main__":
    run()
