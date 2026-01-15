from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from app.nodes.cart import Cart


@dataclass
class PricingResult:
    subtotal: Decimal
    discount: Decimal
    shipping: Decimal
    total: Decimal
    coupon: Optional[str] = None


def compute_pricing(cart: Cart, coupon: Optional[str] = None) -> PricingResult:
    """
    Bonus:
    - CUPON10: 10% descuento
    - ENVIOGRATIS: envío a 0€
    Reglas:
    - Envío base: 4.99€
    - Envío gratis si subtotal >= 50€
    """
    subtotal = cart.get_total()
    shipping_base = Decimal("4.99")
    free_shipping_threshold = Decimal("50.00")

    discount = Decimal("0.00")
    shipping = Decimal("0.00") if subtotal >= free_shipping_threshold else shipping_base

    c = (coupon or "").strip().upper() or None
    if c == "CUPON10":
        discount = (subtotal * Decimal("0.10")).quantize(Decimal("0.01"))
    elif c == "ENVIOGRATIS":
        shipping = Decimal("0.00")

    total = (subtotal - discount + shipping).quantize(Decimal("0.01"))
    return PricingResult(subtotal=subtotal, discount=discount, shipping=shipping, total=total, coupon=c)
