from __future__ import annotations

import streamlit as st

from app.graph.graph import build_graph
from app.nodes.cart import Cart


def _init_state():
    """
    Inicializa el estado de conversación y el grafo una sola vez por sesión web.
    """
    if "graph" not in st.session_state:
        st.session_state.graph = build_graph()

    if "chat_state" not in st.session_state:
        st.session_state.chat_state = {
            "cart": Cart(),
            "stage": "BROWSING",
            "shipping_name": None,
            "shipping_city": None,
            "coupon": None,
            "history": [],  
            "last_user_message": "",
            "last_bot_message": "",
        }

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant",
                "content": (
                    "🛍️ Hola! Soy tu chatbot de compras.\n\n"
                    "Prueba: '¿Qué productos tenéis?', 'Añade 2 camisetas', 'Ver carrito', "
                    "'Finalizar compra', 'Salir'."
                ),
            }
        ]


def _render_sidebar():
    """
    Sidebar con info del carrito / estado.
    """
    state = st.session_state.chat_state
    cart = state["cart"]

    st.sidebar.header("Estado")
    st.sidebar.write("Stage:", state.get("stage"))

    st.sidebar.header("Carrito")
    if cart.is_empty():
        st.sidebar.write("Vacío")
    else:
        for item in cart.list_items():
            st.sidebar.write(f"{item.product.id} · {item.product.name} · x{item.quantity}")
        st.sidebar.write("Total:", f"{cart.get_total()}€")

    st.sidebar.header("Envío")
    st.sidebar.write("Nombre:", state.get("shipping_name") or "—")
    st.sidebar.write("Ciudad:", state.get("shipping_city") or "—")

    st.sidebar.header("Acciones")
    if st.sidebar.button("🧹 Reiniciar conversación"):
        # Reiniciar todo
        st.session_state.pop("chat_state", None)
        st.session_state.pop("messages", None)
        st.session_state.pop("graph", None)
        st.rerun()


def main():
    st.set_page_config(page_title="Chatbot Carrito", page_icon="🛍️", layout="wide")
    _init_state()

    st.title("🛍️ Chatbot de Carrito")
    _render_sidebar()

    # Pintar historial
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Input del usuario
    user_text = st.chat_input("Escribe tu mensaje…")
    if not user_text:
        return

    # Mostrar mensaje usuario
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.write(user_text)

    # Ejecutar 1 turno del grafo LangGraph
    state = st.session_state.chat_state
    state["last_user_message"] = user_text

    new_state = st.session_state.graph.invoke(state)

    # Guardar estado actualizado (LangGraph devuelve dict)
    st.session_state.chat_state = new_state

    bot_text = new_state.get("last_bot_message", "")
    st.session_state.messages.append({"role": "assistant", "content": bot_text})

    with st.chat_message("assistant"):
        st.write(bot_text)

    if new_state.get("stage") == "DONE":
        st.info("Conversación finalizada. Puedes reiniciar desde la barra lateral.")


if __name__ == "__main__":
    main()

