from __future__ import annotations

from typing import Dict, Any, Optional

from app.graph.state import ChatState
from app.nodes.intent import (
    parse_intent,
    INTENT_SHOW_CATALOG,
    INTENT_SHOW_CART,
    INTENT_ADD,
    INTENT_REMOVE,
    INTENT_UPDATE_QUANTITY,
    INTENT_CHECKOUT,
    INTENT_SHIPPING_INFO,
    INTENT_EXIT,
    INTENT_APPLY_COUPON,
    INTENT_HELP,
    INTENT_UNDO,
    INTENT_UNKNOWN,
)

from app.services import store
from app.services.pricing import compute_pricing

def _find_product_id_from_query(query: str) -> Optional[str]:
    if not query:
        return None

    if hasattr(store, "find_product_by_name"):
        p = store.find_product_by_name(query)
        return p.id if p else None

    if hasattr(store, "search_by_name"):
        p = store.search_by_name(query)
        return p.id if p else None

    return None


def route_intent(state: ChatState) -> Dict[str, Any]:
    parsed = parse_intent(state.get("last_user_message", ""))
    return {"_intent": parsed}


def show_catalog(state: ChatState) -> Dict[str, Any]:
    msg = store.format_catalog() if hasattr(store, "format_catalog") else "No hay catálogo formateado."
    return {"last_bot_message": msg, "stage": "BROWSING"}


def show_cart(state: ChatState) -> Dict[str, Any]:
    cart = state["cart"]
    if cart.is_empty():
        msg = "🛒 Tu carrito está vacío."
    else:
        lines = ["🛒 Tu carrito:"]
        for item in cart.list_items():
            lines.append(f"- {item.product.id}: {item.product.name} x{item.quantity} = {item.total_price()}€")
        lines.append(f"Total: {cart.get_total()}€")
        msg = "\n".join(lines)

    return {"last_bot_message": msg, "stage": "EDITING_CART"}


def add_to_cart(state: ChatState) -> Dict[str, Any]:
    intent = state.get("_intent")
    qty = getattr(intent, "quantity", None) or 1

    product_id = getattr(intent, "product_id", None)
    if not product_id:
        q = getattr(intent, "product_query", None)
        if q:
            product_id = _find_product_id_from_query(q)

    if not product_id:
        return {"last_bot_message": "No he podido identificar el producto. Prueba con el id (ej: 'Quiero el 103')."}

    try:
        history = state.get("history", [])
        history.append(snapshot_state_for_undo(state))
        state["history"] = history
        state["cart"].add_product(product_id, qty)
        msg = f"✅ Añadido al carrito: {product_id} x{qty}."
    except Exception as e:
        msg = f"⚠️ No he podido añadirlo: {e}"

    return {"last_bot_message": msg, "stage": "EDITING_CART"}

def snapshot_state_for_undo(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Guarda un snapshot mínimo para deshacer.
    """
    return {
        "cart": deepcopy(state["cart"]),
        "coupon": state.get("coupon"),
        "shipping_name": state.get("shipping_name"),
        "shipping_city": state.get("shipping_city"),
        "stage": state.get("stage", "BROWSING"),
    }


def undo_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Restaura el último snapshot del historial.
    """
    history = state.get("history", [])
    if not history:
        return {"last_bot_message": "No hay nada que deshacer."}

    snap = history.pop()

    # Restaurar snapshot
    state["cart"] = snap["cart"]
    state["coupon"] = snap.get("coupon")
    state["shipping_name"] = snap.get("shipping_name")
    state["shipping_city"] = snap.get("shipping_city")
    state["stage"] = snap.get("stage", "BROWSING")

    return {
        "last_bot_message": "↩️ Última acción deshecha.",
        "history": history,
        "stage": state["stage"],
        "coupon": state.get("coupon"),
        "shipping_name": state.get("shipping_name"),
        "shipping_city": state.get("shipping_city"),
        "cart": state["cart"],
    }


def apply_coupon(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Aplica cupón al estado y muestra resumen de precios.
    Cupones:
      - CUPON10: 10% descuento
      - ENVIOGRATIS: envío a 0€
    """
    intent = state.get("_intent")
    extra = getattr(intent, "extra", None) or {}
    coupon = (extra.get("coupon") or "").strip().upper()

    if not coupon:
        return {"last_bot_message": "Dime el cupón. Ej: 'Cupón CUPON10' o 'Cupón ENVIOGRATIS'."}

    # Guardar snapshot para undo (aplicar cupón también se puede deshacer)
    history = state.get("history", [])
    history.append(snapshot_state_for_undo(state))

    # Actualizar cupón
    state["coupon"] = coupon

    pricing = compute_pricing(state["cart"], coupon=coupon)
    msg = (
        f"🏷️ Cupón aplicado: {pricing.coupon}\n"
        f"Subtotal: {pricing.subtotal}€\n"
        f"Descuento: -{pricing.discount}€\n"
        f"Envío: {pricing.shipping}€\n"
        f"Total: {pricing.total}€"
    )

    return {"last_bot_message": msg, "coupon": coupon, "history": history}

def remove_from_cart(state: ChatState) -> Dict[str, Any]:
    intent = state.get("_intent")
    product_id = getattr(intent, "product_id", None)

    if not product_id:
        q = getattr(intent, "product_query", None)
        if q:
            product_id = _find_product_id_from_query(q)

    if not product_id:
        return {"last_bot_message": "¿Qué producto quieres quitar? Dime el id (ej: 'Quita el 101')."}

    try:
        state["cart"].remove_product(product_id)
        msg = f"🗑️ Quitado del carrito: {product_id}."
    except Exception as e:
        msg = f"⚠️ No he podido quitarlo: {e}"

    return {"last_bot_message": msg, "stage": "EDITING_CART"}


def update_quantity(state: ChatState) -> Dict[str, Any]:
    intent = state.get("_intent")
    qty = getattr(intent, "quantity", None)
    product_id = getattr(intent, "product_id", None)

    if qty is None:
        return {"last_bot_message": "Dime qué cantidad quieres poner (ej: 'Pon 3 del 101')."}

    if not product_id:
        q = getattr(intent, "product_query", None)
        if q:
            product_id = _find_product_id_from_query(q)

    if not product_id:
        return {"last_bot_message": "¿De qué producto quieres cambiar la cantidad? (ej: 'Pon 3 del 101')."}

    try:
        state["cart"].update_quantity(product_id, qty)
        msg = f"🔁 Actualizado: {product_id} ahora x{qty}."
    except Exception as e:
        msg = f"⚠️ No he podido actualizar: {e}"

    return {"last_bot_message": msg, "stage": "EDITING_CART"}


def shipping_info(state: ChatState) -> Dict[str, Any]:
    intent = state.get("_intent")
    extra = getattr(intent, "extra", None) or {}
    name = extra.get("name")
    city = extra.get("city")

    updates: Dict[str, Any] = {}
    if name:
        updates["shipping_name"] = name
    if city:
        updates["shipping_city"] = city

    # si falta algo, pedirlo
    shipping_name = updates.get("shipping_name", state.get("shipping_name"))
    shipping_city = updates.get("shipping_city", state.get("shipping_city"))

    if not shipping_name or not shipping_city:
        updates["stage"] = "COLLECT_SHIPPING"
        updates["last_bot_message"] = "Me falta un dato. Dime tu nombre y ciudad (ej: 'Me llamo Ana y vivo en Sevilla')."
        return updates

    # si ya está, pasamos a confirmar
    return checkout({**state, **updates})


def checkout(state: ChatState) -> Dict[str, Any]:
    cart = state["cart"]
    if cart.is_empty():
        return {"last_bot_message": "🛒 Tu carrito está vacío. Añade algo antes de finalizar."}

    if not state.get("shipping_name") or not state.get("shipping_city"):
        return {
            "stage": "COLLECT_SHIPPING",
            "last_bot_message": "Para finalizar, dime tu nombre y ciudad. Ej: 'Me llamo Jesús y vivo en Madrid'.",
        }

    msg = (
        f"✅ Pedido confirmado.\n"
        f"Cliente: {state['shipping_name']}\n"
        f"Ciudad: {state['shipping_city']}\n"
        f"Total: {cart.get_total()}€\n"
        f"Gracias por tu compra 👋"
    )
    return {"stage": "DONE", "last_bot_message": msg}


def exit_chat(state: ChatState) -> Dict[str, Any]:
    return {"stage": "DONE", "last_bot_message": "👋 ¡Hasta luego!"}

def help_node(state: ChatState) -> Dict[str, Any]:
    msg = (
        "🆘 Ayuda rápida:\n"
        "- '¿Qué productos tenéis?' → ver catálogo\n"
        "- 'Añade 2 camisetas azules' / 'Quiero el 103' → añadir\n"
        "- 'Quita el 101' → quitar\n"
        "- 'Ver carrito' → ver carrito\n"
        "- 'Finalizar compra' → checkout\n"
        "- 'Me llamo X y vivo en Y' → datos envío\n"
        "- 'Cupón CUPON10' / 'Cupón ENVIOGRATIS' → aplicar cupón\n"
        "- 'Deshacer' → undo última acción\n"
        "- 'Salir' → terminar"
    )
    return {"last_bot_message": msg}

def fallback(state: ChatState) -> Dict[str, Any]:
    return {
        "last_bot_message": "No te he entendido. Prueba: 'ver productos', 'añade 2 camisetas', 'ver carrito', 'finalizar compra' o 'salir'."
    }
