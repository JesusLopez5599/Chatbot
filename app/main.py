# app/main.py
from __future__ import annotations

from app.graph.graph import build_graph
from app.nodes.cart import Cart


def main() -> None:
    graph = build_graph()

    # Estado inicial como dict (LangGraph-friendly)
    state = {
        "cart": Cart(),
        "stage": "BROWSING",
        "shipping_name": None,
        "shipping_city": None,
        "last_user_message": "",
        "last_bot_message": "",
        "history": [],
        "coupons_applied": [],
    }

    print("🛍️ Chatbot carrito (LangGraph)")
    print("Escribe: 'ver productos', 'añade 2 camisetas', 'ver carrito', 'finalizar compra', 'salir'")
    print("-" * 60)

    while True:
        user = input("Tú: ").strip()
        if not user:
            continue

        state["last_user_message"] = user

        # Ejecuta un turno
        state = graph.invoke(state)

        print(f"Bot: {state.get('last_bot_message', '')}")

        if state.get("stage") == "DONE":
            break


if __name__ == "__main__":
    main()
