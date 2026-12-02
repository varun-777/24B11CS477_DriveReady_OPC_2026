
from team import graph
import logging
import uuid
import sys

from langgraph.types import Command
from langgraph.errors import GraphRecursionError

# Enable UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


# ---------------- LOGGING ----------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler("team.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ],
    force=True
)


# ---------------- APPLICATION ----------------

print("=" * 55)
print("       Sweet Crumbs Home Bakery")
print("=" * 55)

print("Type a customer message.")
print("Start owner requests with 'Owner:'.")
print("Type 'quit' to exit.")


while True:

    msg = input("\n> ").strip()

    if msg.lower() in ("quit", "exit", "q"):
        print("Goodbye!")
        break

    if not msg:
        continue

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        },
        "recursion_limit": 15
    }

    try:

        result = graph.invoke(
            {
                "message": msg,
                "done": []
            },
            config
        )

        # ---------------- OWNER APPROVAL ----------------

        if "__interrupt__" in result:

            interrupt_data = result["__interrupt__"][0].value

            order = interrupt_data["order"]

            print("\n" + "=" * 45)
            print("          OWNER APPROVAL REQUIRED")
            print("=" * 45)

            print(f"Customer : {order['name']}")
            print(f"Item     : {order['item']}")
            print(f"Quantity : {order['qty']}")
            print(f"Pickup   : {order['date']}")
            print(f"Eggless  : {order['eggless']}")
            print(f"Total    : Rs {order['total']}")

            decision = input("\nApprove order? (yes/no): ").strip()

            result = graph.invoke(
                Command(resume=decision),
                config
            )

        # ---------------- FINAL RESPONSE ----------------

        print("\nBot:", result.get(
            "reply",
            "Request processed."
        ))

    except GraphRecursionError:

        print(
            "Bot: Sorry, that took longer than expected. "
            "Please try again."
        )

    except Exception:

        logging.getLogger("team").exception(
            "Application error"
        )

        print(
            "Bot: Sorry, something went wrong. "
            "Please check team.log."
        )
