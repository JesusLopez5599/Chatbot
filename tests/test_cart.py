# tests/test_cart.py
from decimal import Decimal

import pytest

# Importamos el módulo (no solo la clase) para poder monkeypatchar find_product_by_id
import app.nodes.cart as cart_module
from app.services.store import Product


def make_product(
    pid: str = "101",
    name: str = "Producto test",
    price: str = "10.00",
    stock: int = 10,
) -> Product:
    """Helper para crear productos fácilmente en tests."""
    return Product(id=pid, name=name, price=Decimal(price), stock=stock)


def test_add_product_creates_item_and_decreases_stock(monkeypatch):
    """
    Al añadir un producto:
    - se crea el item en carrito
    - se descuenta stock del producto
    """
    product = make_product(stock=5)

    # Mock de find_product_by_id para devolver nuestro producto
    monkeypatch.setattr(cart_module, "find_product_by_id", lambda _pid: product)

    cart = cart_module.Cart()
    cart.add_product("101", 2)

    assert "101" in cart.items
    assert cart.items["101"].quantity == 2
    assert product.stock == 3  # 5 - 2


def test_add_product_twice_accumulates_and_decreases_stock(monkeypatch):
    """
    Si añades el mismo producto dos veces:
    - la cantidad se acumula
    - el stock se descuenta por cada operación
    """
    product = make_product(stock=10)
    monkeypatch.setattr(cart_module, "find_product_by_id", lambda _pid: product)

    cart = cart_module.Cart()
    cart.add_product("101", 3)
    cart.add_product("101", 2)

    assert cart.items["101"].quantity == 5
    assert product.stock == 5  # 10 - 3 - 2


def test_add_product_invalid_quantity_raises(monkeypatch):
    """
    Quantity inválida:
    - no int
    - <= 0
    """
    product = make_product(stock=10)
    monkeypatch.setattr(cart_module, "find_product_by_id", lambda _pid: product)

    cart = cart_module.Cart()

    with pytest.raises(cart_module.InvalidQuantityError):
        cart.add_product("101", 0)

    with pytest.raises(cart_module.InvalidQuantityError):
        cart.add_product("101", -1)

    with pytest.raises(cart_module.InvalidQuantityError):
        cart.add_product("101", 2.5)  # type: ignore[arg-type]


def test_add_product_out_of_stock_raises(monkeypatch):
    """Si no hay stock suficiente debe lanzar OutOfStockError."""
    product = make_product(stock=1)
    monkeypatch.setattr(cart_module, "find_product_by_id", lambda _pid: product)

    cart = cart_module.Cart()

    with pytest.raises(cart_module.OutOfStockError):
        cart.add_product("101", 2)

    assert cart.is_empty()
    assert product.stock == 1  # stock no cambia si falla


def test_remove_product_returns_stock(monkeypatch):
    """
    Al eliminar un producto:
    - se devuelve el stock al catálogo
    - el item desaparece del carrito
    """
    product = make_product(stock=5)
    monkeypatch.setattr(cart_module, "find_product_by_id", lambda _pid: product)

    cart = cart_module.Cart()
    cart.add_product("101", 2)  # stock 5 -> 3

    cart.remove_product("101")

    assert cart.is_empty()
    assert product.stock == 5  # vuelve a su stock original


def test_update_quantity_adjusts_stock_up_and_down(monkeypatch):
    """
    update_quantity:
    - si sube cantidad: descuenta stock adicional
    - si baja cantidad: devuelve stock
    """
    product = make_product(stock=10)
    monkeypatch.setattr(cart_module, "find_product_by_id", lambda _pid: product)

    cart = cart_module.Cart()
    cart.add_product("101", 2)  # stock 10 -> 8

    # Subimos de 2 a 5 (delta +3): stock 8 -> 5
    cart.update_quantity("101", 5)
    assert cart.items["101"].quantity == 5
    assert product.stock == 5

    # Bajamos de 5 a 1 (delta -4): stock 5 -> 9
    cart.update_quantity("101", 1)
    assert cart.items["101"].quantity == 1
    assert product.stock == 9


def test_get_total_calculates_correct_sum(monkeypatch):
    """El total debe sumar precio * cantidad usando Decimal."""
    product = make_product(price="12.50", stock=10)
    monkeypatch.setattr(cart_module, "find_product_by_id", lambda _pid: product)

    cart = cart_module.Cart()
    cart.add_product("101", 2)  # 12.50 * 2 = 25.00

    assert cart.get_total() == Decimal("25.00")
