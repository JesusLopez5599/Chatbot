# Aquí se va el código que representa la tienda. Además va a contener el catálogo de productos y las funciones para buscarlos.
# Como no hay muchos productos, el catálogo se puede definir como una lista de diccionarios.

from __future__ import annotations
from typing import List, Dict, Optional
from dataclasses import dataclass
from decimal import Decimal

@dataclass()
class Product:
    """
    Representa un producto en la tienda.
    """
    id: str
    name: str
    price: Decimal
    stock: int 
    category: str = ""
    description: str = ""
    
# Catálogo de productos
CATALOGO: List[Product] = [
    Product(id="101", name="Camiseta azul", price=Decimal("14.99"), category="Ropa", description="Camiseta de algodón azul, talla M", stock=10),
    Product(id="102", name="Camiseta negra", price=Decimal("14.99"), category="Ropa", description="Camiseta de algodón negra, talla L", stock=5),
    Product(id="103", name="Pantalón vaquero", price=Decimal("39.90"), category="Ropa", description="Pantalón vaquero clásico, talla 32", stock=8),
    Product(id="104", name="Zapatillas deportivas", price=Decimal("59.00"), category="Calzado", description="Zapatillas deportivas para correr", stock=3),
    Product(id="105", name="Calcetines (pack 3)", price=Decimal("6.50"), category="Ropa", description="Pack de calcetines de algodón", stock=20),
    Product(id="106", name="Mochila urbana", price=Decimal("29.95"), category="Accesorios", description="Mochila urbana resistente", stock=7),
    Product(id="107", name="Botella térmica", price=Decimal("12.00"), category="Accesorios", description="Botella térmica de acero inoxidable", stock=15),
    Product(id="108", name="Auriculares", price=Decimal("24.99"), category="Electrónica", description="Auriculares inalámbricos con cancelación de ruido", stock=12),
    Product(id="109", name="Cargador USB-C", price=Decimal("18.50"), category="Electrónica", description="Cargador USB-C de alta velocidad", stock=25),
    Product(id="110", name="Libro: Python básico", price=Decimal("22.00"), category="Libros", description="Introducción a la programación en Python", stock=9),
    Product(id="111", name="Dune", price=Decimal("25.00"), category="Libros", description="Novela de ciencia ficción de Frank Herbert", stock=4),
    Product(id="112", name="Lámpara de escritorio", price=Decimal("34.99"), category="Hogar", description="Lámpara de escritorio moderna", stock=6),
    Product(id="113", name="Pizza Margarita", price=Decimal("8.99"), category="Comida", description="Pizza clásica con tomate, mozzarella y albahaca", stock=10),
    Product(id="114", name="Hamburguesa Clásica", price=Decimal("10.50"), category="Comida", description="Hamburguesa con carne, lechuga, tomate y queso", stock=8),
    Product(id="115", name="Ensalada César", price=Decimal("7.25"), category="Comida", description="Ensalada con pollo a la parrilla, lechuga romana y aderezo César", stock=12),
    Product(id="116", name="Sushi Variado", price=Decimal("15.00"), category="Comida", description="Sushi variado con salmón, atún y vegetales frescos", stock=5),
]

# Funciones para buscar productos en el catálogo
def find_product_by_id(product_id: str) -> Optional[Product]:
    """
    Busca un producto en el catálogo por su ID.
    Devuelve el producto si se encuentra, o None si no existe.
    """
    for product in CATALOGO:
        if product.id == product_id:
            return product
    return None

# Función para listar todos los productos
def list_all_products() -> List[Product]:
    """
    Devuelve una lista con todos los productos del catálogo.
    """
    return CATALOGO

# Función para buscar productos por categoría
def find_products_by_category(category: str) -> List[Product]:
    """
    Busca productos en el catálogo por categoría.
    Devuelve una lista de productos que pertenecen a la categoría dada.
    """
    return [product for product in CATALOGO if product.category.lower() == category.lower()]

# Función para buscar productos por rango de precio
def find_products_by_price_range(min_price: Decimal, max_price: Decimal) -> List[Product]:
    """
    Busca productos en el catálogo dentro de un rango de precio.
    Devuelve una lista de productos cuyo precio está entre min_price y max_price.
    """
    return [product for product in CATALOGO if min_price <= product.price <= max_price]

# Función para buscar productos por nombre (búsqueda parcial)
def find_products_by_name(name_query: str) -> List[Product]:
    """
    Busca productos en el catálogo por nombre (búsqueda parcial).
    Devuelve una lista de productos cuyo nombre contiene la cadena name_query.
    """
    return [product for product in CATALOGO if name_query.lower() in product.name.lower()]

# Función para buscar productos por descripción (búsqueda parcial)
def find_products_by_description(description_query: str) -> List[Product]:
    """
    Busca productos en el catálogo por descripción (búsqueda parcial).
    Devuelve una lista de productos cuya descripción contiene la cadena description_query.
    """
    return [product for product in CATALOGO if description_query.lower() in product.description.lower()]

def format_catalog() -> str:
    """
    Devuelve el catálogo formateado como texto legible
    para mostrarlo en la CLI o chatbot.
    """
    lines = ["Productos disponibles en la tienda:"]
    for product in CATALOGO:
        lines.append(f"ID: {product.id}\n"
                     f"Nombre: {product.name}\n"
                     f"Precio: ${product.price}\n"
                     f"Categoría: {product.category}\n"
                     f"Descripción: {product.description}\n"
                     f"Stock disponible: {product.stock}\n"
                     "-------------------------")
    return "\n".join(lines)

#Gestion de stock
#Excepción base para errores de stock
class StockError(Exception):
    pass

# Clase cuando no hay suficiente stock disponible
class OutOfStockError(StockError):
    pass

# Cantidad inválida de stock
class InvalidStockQuantityError(StockError):
    pass

def check_stock_availability(product_id: str, quantity: int) -> bool:
    """
    Verifica si hay suficiente stock disponible para un producto dado.
    Lanza OutOfStockError si no hay suficiente stock.
    Lanza InvalidStockQuantityError si la cantidad es negativa.
    Devuelve True si hay suficiente stock.
    """
    if quantity < 0:
        raise InvalidStockQuantityError(f"La cantidad solicitada no puede ser negativa: {quantity}")
    
    product = find_product_by_id(product_id)
    if product is None:
        raise StockError(f"Producto con ID {product_id} no encontrado en el catálogo.")
    
    if product.stock < quantity:
        raise OutOfStockError(f"No hay suficiente stock para el producto '{product.name}'. Stock disponible: {product.stock}, cantidad solicitada: {quantity}")
    
    return True

def reserve_stock(product_id: str, quantity: int) -> None:
    """
    Reserva una cantidad de stock para un producto dado.
    Disminuye el stock disponible del producto.
    Lanza OutOfStockError si no hay suficiente stock.
    Lanza InvalidStockQuantityError si la cantidad es negativa.
    """
    if quantity < 0:
        raise InvalidStockQuantityError(f"La cantidad a reservar no puede ser negativa: {quantity}")
    
    product = find_product_by_id(product_id)
    if product is None:
        raise StockError(f"Producto con ID {product_id} no encontrado en el catálogo.")
    
    if product.stock < quantity:
        raise OutOfStockError(f"No hay suficiente stock para reservar el producto '{product.name}'. Stock disponible: {product.stock}, cantidad solicitada: {quantity}")
    
    # Actualizar el stock (crear un nuevo objeto Product con el stock actualizado)
    updated_product = Product(
        id=product.id,
        name=product.name,
        price=product.price,
        category=product.category,
        description=product.description,
        stock=product.stock - quantity
    )
    
    # Reemplazar el producto en el catálogo
    index = CATALOGO.index(product)
    CATALOGO[index] = updated_product
    
def release_stock(product_id: str, quantity: int) -> None:
    """
    Libera una cantidad de stock para un producto dado.
    Aumenta el stock disponible del producto.
    Lanza InvalidStockQuantityError si la cantidad es negativa.
    """
    if quantity < 0:
        raise InvalidStockQuantityError(f"La cantidad a liberar no puede ser negativa: {quantity}")
    
    product = find_product_by_id(product_id)
    if product is None:
        raise StockError(f"Producto con ID {product_id} no encontrado en el catálogo.")
    
    # Actualizar el stock (crear un nuevo objeto Product con el stock actualizado)
    updated_product = Product(
        id=product.id,
        name=product.name,
        price=product.price,
        category=product.category,
        description=product.description,
        stock=product.stock + quantity
    )
    
    # Reemplazar el producto en el catálogo
    index = CATALOGO.index(product)
    CATALOGO[index] = updated_product


