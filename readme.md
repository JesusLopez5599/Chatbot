# Chatbot de Carrito de Compras 

Proyecto desarrollado como prueba técnica, 3º fase del proceso de selección.

Consiste en un chatbot por línea de comandos (CLI) que permite a un usuario interactuar con un catálogo de productos, gestionar un carrito de compras y finalizar un pedido, utilizando Python y el framework conversacional LangGraph.



## Funcionalidades principales

- Mostrar catálogo de productos
- Añadir productos al carrito 
- Eliminar productos del carrito
- Modificar cantidades
- Mostrar el contenido del carrito y el total
- Flujo de checkout con recogida de datos de envío
- Gestión de estados conversacionales mediante langGraph
- Tests unitarios para lógica de dominio

### Extras 
- Gestión de estados con LangGraph
- Cupones de descuento 
- Deshacer última acción 
- Persistencia del estado 
- Frontend web con **Streamlit**
- Tests automatizados


## Arquitectura del proyecto

El proyecto está organizado siguiendo una separación clara de responsabilidades:

app/
├── main.py 
├── frontend/
│ └── streamlit_app.py
├── graph/
│ ├── state.py 
│ └── graph.py 
├── nodes/
│ ├── intent.py 
│ ├── bot_nodes.py 
│ └── cart.py 
├── services/
│ ├── persistence.py
│ ├── pricing.py
│ ├── search.py
│ └── store.py 
tests/
│ ├──test_env.py
└── test_cart.py 

### Explicación de los nodos y estados del grafo de LangGraph
El estado (ChatState) es un diccionario persistente entre turnos, cada mensaje del usuario se parsea con un intent parser y un nodo router decide la transión según la intención detectada.

Entre los estados principales encontramos para explorar catálogo, gestionar el carrito, recoger datos de envío y para terminar la conversación.

Nodos principales: show_catalog, add_to_cart, remove_from_cart, update_quantity, checkout, shipping_info, apply_coupon, undo

### Justificación de decisiones de diseño principales

- Separación clara de capas.
- Frontend desacoplado, reutilizando exactamente el mismo grafo.

## Ejecución del proyecto

### Capas principales

- Dominio (`cart.py`, `store.py`)
  - Lógica de negocio pura (carrito, productos, stock)
  - Independiente del flujo conversacional
- Parser de intención (`intent.py`)
  - Convierte texto libre en acciones estructuradas
  - No depende de LLMs
- LangGraph
  - Orquesta el flujo conversacional
  - Gestiona estados y transiciones
- CLI
  - Interfaz mínima por consola para interactuar con el bot

### Crear entorno virtual

```bash
python -m venv .venv
source .venv/bin/activate
```

### Instalar dependencias

```bash
pip install -r requirements.txt
```

### Ejecutar el chatbot

```bash
python -m app.main
```

### Ejecutar frontend web

```bash
streamlit run app/frontend/streamlit_app.py
```
