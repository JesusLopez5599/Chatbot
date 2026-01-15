# app/graph/state.py
from __future__ import annotations

from typing import Optional, TypedDict, Any

from app.nodes.cart import Cart


class ChatState(TypedDict, total=False):
    """
    Estado del chatbot como diccionario (lo que LangGraph maneja mejor).
    """
    cart: Cart
    stage: str

    shipping_name: Optional[str]
    shipping_city: Optional[str]

    last_user_message: str
    last_bot_message: str

    # intent parseado del turno (objeto ParsedIntent)
    _intent: Any
