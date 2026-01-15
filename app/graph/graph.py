# app/graph/graph.py
from __future__ import annotations

from langgraph.graph import StateGraph, END

from app.graph.state import ChatState
from app.nodes.intent import (
    INTENT_SHOW_CATALOG,
    INTENT_SHOW_CART,
    INTENT_ADD,
    INTENT_REMOVE,
    INTENT_UPDATE_QUANTITY,
    INTENT_CHECKOUT,
    INTENT_SHIPPING_INFO,
    INTENT_EXIT,
    INTENT_APPLY_COUPON,
    INTENT_UNKNOWN,
    INTENT_HELP,
    INTENT_UNDO,
)
from app.nodes.bot_nodes import (
    route_intent,
    show_catalog,
    show_cart,
    add_to_cart,
    remove_from_cart,
    update_quantity,
    checkout,
    shipping_info,
    exit_chat,
    fallback,
    apply_coupon,
    undo_node,
    help_node,
)


def _route(state: ChatState) -> str:
    intent = state.get("_intent")
    it = getattr(intent, "intent_type", None)

    if it == INTENT_SHOW_CATALOG:
        return "show_catalog"
    if it == INTENT_SHOW_CART:
        return "show_cart"
    if it == INTENT_ADD:
        return "add_to_cart"
    if it == INTENT_REMOVE:
        return "remove_from_cart"
    if it == INTENT_UPDATE_QUANTITY:
        return "update_quantity"
    if it == INTENT_CHECKOUT:
        return "checkout"
    if it == INTENT_SHIPPING_INFO:
        return "shipping_info"
    if it == INTENT_EXIT:
        return "exit_chat"
    if it == INTENT_APPLY_COUPON:
        return "apply_coupon"
    if it == INTENT_UNDO: 
        return "undo"
    if it == INTENT_HELP: 
        return "help"
    return "fallback"


def build_graph():
    g = StateGraph(ChatState)

    g.add_node("route_intent", route_intent)
    g.add_node("show_catalog", show_catalog)
    g.add_node("show_cart", show_cart)
    g.add_node("add_to_cart", add_to_cart)
    g.add_node("remove_from_cart", remove_from_cart)
    g.add_node("update_quantity", update_quantity)
    g.add_node("checkout", checkout)
    g.add_node("shipping_info", shipping_info)
    g.add_node("exit_chat", exit_chat)
    g.add_node("fallback", fallback)
    g.add_node("apply_coupon", apply_coupon)
    g.add_node("undo", undo_node)
    g.add_node("help", help_node)

    g.set_entry_point("route_intent")

    g.add_conditional_edges(
        "route_intent",
        _route,
        {
            "show_catalog": "show_catalog",
            "show_cart": "show_cart",
            "add_to_cart": "add_to_cart",
            "remove_from_cart": "remove_from_cart",
            "update_quantity": "update_quantity",
            "checkout": "checkout",
            "shipping_info": "shipping_info",
            "exit_chat": "exit_chat",
            "apply_coupon": "apply_coupon",
            "undo": "undo",
            "help": "help",
            "fallback": "fallback",
        },
    )

    for node in [
        "show_catalog",
        "show_cart",
        "add_to_cart",
        "remove_from_cart",
        "update_quantity",
        "checkout",
        "shipping_info",
        "fallback",
        "exit_chat",
        "apply_coupon",
        "undo",
        "help",
    ]:
        g.add_edge(node, END)

    return g.compile()
