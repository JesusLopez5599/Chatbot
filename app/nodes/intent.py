"""
Convierte texto libre del usuario en una intención estructurada para que
los nodos/grafo trabajen con datos (no con lenguaje natural).

- Fácil de testear y mantener.
- Fácil de extender con nuevas intenciones.
- Mantiene LangGraph limpio y enfocado en la lógica del flujo.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Dict, Any

# Tipos/constantes de intenciones

INTENT_SHOW_CATALOG = "show_catalog"
INTENT_SHOW_CART = "show_cart"
INTENT_ADD = "add_to_cart"
INTENT_REMOVE = "remove_from_cart"
INTENT_UPDATE_QUANTITY = "update_quantity"
INTENT_CHECKOUT = "checkout"
INTENT_SHIPPING_INFO = "shipping_info"
INTENT_EXIT = "exit"
INTENT_UNKNOWN = "unknown"
INTENT_APPLY_COUPON = "apply_coupon"
INTENT_UNDO = "undo"
INTENT_HELP = "help"


@dataclass()
class ParsedIntent:
    intent_type: str
    quantity: Optional[int] = None
    product_id: Optional[str] = None
    product_query: Optional[str] = None
    raw: str = ""
    extra: Optional[Dict[str, Any]] = None

# Regex y palabras clave

# captura una cantidad
RE_QTY = re.compile(r"\b(\d+)\b")

# Captura un ID de producto (por ejemplo 101, 202, etc.)
RE_PRODUCT_ID = re.compile(r"\b(\d{3,6})\b")

# Palabras que suelen indicar salir
EXIT_WORDS = {"salir", "adios", "adiós", "terminar", "cerrar"}

# Palabras para mostrar catálogo
SHOW_CATALOG_WORDS = {"catálogo", "catalogo", "productos", "ver", "mostrar", "listar"}

# Palabras para mostrar carrito
SHOW_CART_WORDS = {"carrito", "cesta"}

# Palabras para checkout
CHECKOUT_WORDS = {"checkout", "pagar", "comprar", "finalizar"}

# Palabras para añadir
ADD_WORDS = {"añade", "anade", "añadir", "anadir", "agregar", "poner", "mete", "quiero"}

# Palabras para eliminar
REMOVE_WORDS = {"quita", "quitar", "elimina", "eliminar", "borra", "saca", "sacar"}

# Palabras para actualizar cantidad
UPDATE_WORDS = {"actualiza", "actualizar", "cambia", "cambiar", "modifica", "modificar", "pon"}


# Para datos del envío (muy simple)
RE_NAME_CITY = re.compile(
    r"(?:me llamo\s+(?P<name>[\w\s]+?))?(?:\s*(?:y\s*)?)?(?:vivo en\s+(?P<city>[\w\s]+))?$",
    re.IGNORECASE,
)


# Helpers

def _normalize_text(text: str) -> str:
    """Normaliza el texto para facilitar el matching."""
    return (text or "").strip().lower()

def _tokenize(text: str) -> set:
    """Tokeniza en palabras para evitar falsos positivos por subcadena."""
    return set(re.findall(r"[a-záéíóúñ]+", text.lower()))

def _extract_quantity(text: str) -> Optional[int]:
    """Extrae una cantidad del texto usando regex."""
    match = RE_QTY.search(text)
    if not match:
        return None
    try:
        return int(match.group(1))
    except ValueError:
        return None


def _extract_product_id(text: str) -> Optional[str]:
    """Extrae un ID de producto del texto usando regex."""
    match = RE_PRODUCT_ID.search(text)
    if not match:
        return None
    return match.group(1)


def _extract_product_query(text: str) -> Optional[str]:
    """
    Intenta construir un nombre de producto a partir del texto eliminando "ruido".
    Ej:
    "Añade 2 camisetas azules" -> "camisetas azules"
    """
    t = _normalize_text(text)

    # Quitamos números
    t = re.sub(r"\b\d+\b", " ", t)

    # Quitamos palabras que suelen ser ruido
    noise_words = [
        "añade", "anade", "añadir", "anadir", "agregar", "pon", "poner", "mete", "quiero",
        "quita", "quitar", "elimina", "eliminar", "borra", "saca", "sacar",
        "producto", "productos",
        "carrito", "cesta", "mi",
        "por favor", "porfa",
        "un", "una", "unos", "unas",
        "del", "de", "la", "el", "los", "las",
        "al",
    ]
    pattern = r"\b(" + "|".join(map(re.escape, noise_words)) + r")\b"
    t = re.sub(pattern, " ", t)

    # compactar espacios
    t = re.sub(r"\s+", " ", t).strip()
    return t if t else None


# Parser principal

def parse_intent(user_text: str) -> ParsedIntent:
    """Parsea el texto del usuario y devuelve una intención estructurada."""
    raw = user_text or ""
    text = _normalize_text(raw)
    tokens = _tokenize(text)
    product_id = _extract_product_id(text)
    quantity = _extract_quantity(text)

    # Salir
    if tokens & EXIT_WORDS:
        return ParsedIntent(intent_type=INTENT_EXIT, raw=raw)

    # Mostrar catálogo
    if ("catálogo" in tokens or "catalogo" in tokens or "productos" in tokens) and not (tokens & SHOW_CART_WORDS):
        return ParsedIntent(intent_type=INTENT_SHOW_CATALOG, raw=raw)

    # Mostrar carrito
    if tokens & SHOW_CART_WORDS:
        if not (tokens & REMOVE_WORDS):
            return ParsedIntent(intent_type=INTENT_SHOW_CART, raw=raw)

    # Checkout
    if tokens & CHECKOUT_WORDS and ("compra" in tokens or "checkout" in tokens or "pagar" in tokens):
        return ParsedIntent(intent_type=INTENT_CHECKOUT, raw=raw)

    # Datos de envío
    if "me" in tokens and "llamo" in tokens or ("vivo" in tokens and "en" in tokens):
        m = RE_NAME_CITY.match(raw.strip())
        extra: Dict[str, Any] = {}
        if m:
            name = m.group("name")
            city = m.group("city")
            if name:
                extra["name"] = name.strip()
            if city:
                extra["city"] = city.strip()
        return ParsedIntent(intent_type=INTENT_SHIPPING_INFO, raw=raw, extra=extra or None)

    # Eliminar del carrito
    if tokens & REMOVE_WORDS:
        pid = _extract_product_id(text)
        query = None if pid else _extract_product_query(text)
        return ParsedIntent(intent_type=INTENT_REMOVE, product_id=pid, product_query=query, raw=raw)

    # Actualizar cantidad (mejor detectarlo antes que ADD porque usa "pon")
    if tokens & UPDATE_WORDS and ("cantidad" in tokens or _extract_quantity(text) is not None):
        qty = _extract_quantity(text)
        pid = _extract_product_id(text)
        query = None if pid else _extract_product_query(text)
        if qty is not None:
            return ParsedIntent(intent_type=INTENT_UPDATE_QUANTITY, quantity=qty, product_id=pid, product_query=query, raw=raw)


    # Añadir al carrito
    if (tokens & ADD_WORDS) or product_id:
    # --- FIX: si el único número era el ID, no es cantidad ---
        if product_id and quantity == int(product_id):
            quantity = None

        return ParsedIntent(
            intent_type=INTENT_ADD,
            quantity=quantity or 1,
            product_id=product_id,
            product_query=None if product_id else _extract_product_query(text),
            raw=raw,
        )
        
    #HELP
    if "ayuda" in tokens or "help" in tokens:
        return ParsedIntent(intent_type=INTENT_HELP, raw=raw)
    
    #UNDO
    if "deshacer" in tokens or "undo" in tokens:
        return ParsedIntent(intent_type=INTENT_UNDO, raw=raw)
    
    # Aplicar cupón
    if "cupon" in tokens or "cupón" in tokens or "código" in tokens or "codigo" in tokens:
        # coge el primer token que parezca cupón (alfanum)
        m = re.search(r"\b([A-Za-z0-9]{4,20})\b", raw)
        coupon = m.group(1) if m else None
        return ParsedIntent(intent_type=INTENT_APPLY_COUPON, raw=raw, extra={"coupon": coupon} if coupon else None)
    
    # Fallback
    return ParsedIntent(intent_type=INTENT_UNKNOWN, raw=raw)
