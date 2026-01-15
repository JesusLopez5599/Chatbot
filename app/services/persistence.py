from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

from app.nodes.cart import Cart
from app.services.store import find_product_by_id 


def _cart_to_dict(cart: Cart) -> Dict[str, Any]:
    items = []
    for item in cart.list_items():
        items.append(
            {
                "product_id": item.product.id,
                "quantity": item.quantity,
            }
        )
    return {"items": items}


def _cart_from_dict(data: Dict[str, Any]) -> Cart:
    cart = Cart()
    for it in data.get("items", []):
        pid = str(it.get("product_id"))
        qty = int(it.get("quantity", 1))
    return cart


def load_state(path: str) -> Optional[Dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def save_state(path: str, state: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def serialize_chat_state(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convierte el state a un dict JSON-safe.
    """
    out = dict(state)
    # Cart no es JSON serializable → lo convertimos
    out["cart"] = _cart_to_dict(state["cart"])
    # _intent es objeto → lo eliminamos
    out.pop("_intent", None)
    # history stack puede contener snapshots con Cart → lo limpiamos fuera (ver main.py)
    return out


def deserialize_chat_state(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Reconstruye state desde JSON.
    """
    out = dict(data)
    out["cart"] = _cart_from_dict(out.get("cart", {}))
    return out
