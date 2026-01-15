"""
    Modelo de dominio: Carrito de compras.
    Representa el carrito de compras de un usuario.
    Contiene los productos añadidos al carrito y las operaciones para gestionarlo.
"""

from __future__ import annotations
from typing import Dict, List
from app.services.store import Product, find_product_by_id
from decimal import Decimal
from dataclasses import dataclass

# Excepción personalizada para manejo de errores en el carrito
class CartError(Exception):
    """Error base del carrito de compras."""
    pass


class InvalidQuantityError(CartError):
    """Cantidad inválida."""
    pass


class OutOfStockError(CartError):
    """No hay stock suficiente para la operación solicitada."""
    pass


class ProductNotInCartError(CartError):
    """El producto no está en el carrito."""
    pass

@dataclass()
class CartItem:
    product: Product
    quantity: int

    def total_price(self) -> Decimal:
        """Subtotal = precio * cantidad (usando Decimal)."""
        return self.product.price * Decimal(self.quantity)


class Cart:
    """
    Representa el carrito de compras de un usuario.
    Permite añadir, eliminar y actualizar productos en el carrito,
    así como calcular el total del carrito.
    """

    def __init__(self) -> None:
        # Diccionario para almacenar los items del carrito:
        # Clave: product_id, Valor: CartItem
        self.items: Dict[str, CartItem] = {}

    def is_empty(self) -> bool:
        """True si el carrito está vacío."""
        return len(self.items) == 0

    @staticmethod
    def _validate_quantity(quantity: int) -> None:
        """Valida que la cantidad sea un entero positivo."""
        if not isinstance(quantity, int):
            raise InvalidQuantityError("La cantidad debe ser un entero.")
        if quantity <= 0:
            raise InvalidQuantityError("La cantidad debe ser mayor que cero.")

    def add_product(self, product_id: str, quantity: int) -> None:
        """
        Añade un producto al carrito.

        En esta implementación:
        - Se valida stock disponible.
        - Se descuenta stock del catálogo cuando se añade al carrito.
        """
        self._validate_quantity(quantity)

        product_id = str(product_id).strip()
        product = find_product_by_id(product_id)
        if not product:
            raise CartError("Producto no encontrado en el catálogo.")

        # Cantidad adicional requerida vs stock disponible actual
        if product.stock < quantity:
            raise OutOfStockError("No hay suficiente stock disponible para este producto.")

        if product_id in self.items:
            # Si ya existe, acumulamos y descontamos SOLO lo añadido
            self.items[product_id].quantity += quantity
        else:
            self.items[product_id] = CartItem(product=product, quantity=quantity)

        # Descontar stock por lo que se acaba de añadir
        product.stock -= quantity

    def remove_product(self, product_id: str) -> None:
        """
        Elimina un producto del carrito.

        En esta implementación:
        - Se devuelve al stock la cantidad que estaba en el carrito.
        """
        product_id = str(product_id).strip()
        if product_id not in self.items:
            raise ProductNotInCartError("El producto no está en el carrito.")

        item = self.items[product_id]

        # Devolver stock al catálogo
        item.product.stock += item.quantity

        # Eliminar del carrito
        del self.items[product_id]

    def update_quantity(self, product_id: str, quantity: int) -> None:
        """
        Actualiza la cantidad de un producto en el carrito.

        En esta implementación:
        - Si sube cantidad: requiere stock y lo descuenta.
        - Si baja cantidad: devuelve stock.
        """
        self._validate_quantity(quantity)

        product_id = str(product_id).strip()
        if product_id not in self.items:
            raise ProductNotInCartError("El producto no está en el carrito.")

        item = self.items[product_id]
        current_quantity = item.quantity
        product = item.product

        if quantity == current_quantity:
            return  # No hay cambios

        # Diferencia entre nueva cantidad y la actual
        delta = quantity - current_quantity

        if delta > 0:
            # Necesitamos añadir más unidades -> requiere stock
            if product.stock < delta:
                raise OutOfStockError("No hay suficiente stock disponible para este producto.")
            product.stock -= delta
        else:
            # Reducimos unidades -> devolvemos stock
            product.stock += abs(delta)

        # Actualizar cantidad final en el carrito
        item.quantity = quantity

    def get_total(self) -> Decimal:
        """Calcula el total del carrito."""
        total = Decimal("0.00")
        for item in self.items.values():
            total += item.total_price()
        return total

    def list_items(self) -> List[CartItem]:
        """Devuelve un listado de items del carrito."""
        return list(self.items.values())