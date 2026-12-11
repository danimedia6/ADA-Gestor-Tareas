# ADA-Gestor-Tareas

Proyecto académico en Python 3 para desarrollar un gestor de tareas de escritorio. La FASE 0 establece la estructura del proyecto y su punto de entrada. La FASE 1 incorpora el modelo de datos y sus validaciones. La FASE 2 añade la cola de prioridad mediante un Max-Heap. La FASE 3 incorpora un árbol AVL para indexar las tareas por ID.

La FASE 4 integra ambas estructuras en un servicio para gestionar las tareas activas.

## Ejecución

Desde la raíz del proyecto, ejecuta:

```powershell
python main.py
```

El proyecto utiliza Python 3 y su biblioteca estándar.

## Modelo de datos

`Task` es una `dataclass` de `app.models.task`. Valida sus campos al crear una instancia.

| Campo | Validación |
| --- | --- |
| `id` | Entero mayor que cero. |
| `description` | Cadena con al menos un carácter distinto de un espacio en blanco. |
| `priority` | Cadena con uno de estos valores exactos: `Alta`, `Media` o `Baja`. |
| `due_date` | Objeto `datetime.date` o cadena con una fecha del calendario en formato `AAAA-MM-DD`. Se almacena como `datetime.date`. |
| `category` | Cadena. El valor predeterminado es `General`. |

Un tipo incorrecto genera `TypeError`. Un valor o formato inválido genera `ValueError`.

## Cola de prioridad

`MaxHeap`, en `app.structures.max_heap`, es un montículo binario implementado sobre una lista de Python. Ordena las tareas por prioridad (`Alta`, `Media`, `Baja`), luego por fecha de vencimiento más próxima y, si persiste el empate, por ID menor.

| Operación | Comportamiento | Complejidad temporal |
| --- | --- | --- |
| `push(task)` | Agrega la tarea al final y la intercambia con su padre mientras tenga precedencia. | `O(log n)` amortizado. |
| `peek()` | Devuelve la raíz sin extraerla. | `O(1)`. |
| `pop()` | Extrae la raíz, la sustituye por la última tarea y la baja intercambiándola con el hijo que tenga mayor precedencia. | `O(log n)` amortizado. |
| `remove(task_id)` | Localiza la primera coincidencia por ID, la extrae y reorganiza el montículo hacia arriba o hacia abajo. Devuelve `None` si el ID está ausente. | `O(n)` por la búsqueda lineal. |
| `is_empty()` y `len(heap)` | Consultan si el montículo está vacío y cuántas tareas contiene. | `O(1)`. |

Las reorganizaciones recorren como máximo la altura del montículo. La lista ocupa `O(n)` de espacio para `n` tareas y cada operación usa `O(1)` de espacio auxiliar. `peek()` y `pop()` lanzan `IndexError` si el montículo está vacío.

Conserva la prioridad, la fecha y el ID de cada tarea mientras esté en el montículo. Modificar esos campos directamente puede invalidar el orden.

## Índice de tareas por ID

`AVLTree`, en `app.structures.avl_tree`, es un árbol binario de búsqueda independiente del Max-Heap. Cada nodo guarda una referencia a la tarea, dos enlaces a sus hijos y su altura. El ID de la tarea es la clave y debe conservarse mientras esté indexada.

| Operación | Comportamiento | Complejidad temporal |
| --- | --- | --- |
| `insert(task)` | Inserta la tarea. Un ID duplicado genera `ValueError`. | `O(log n)`. |
| `search(task_id)` | Devuelve la tarea asociada al ID o `None` si está ausente. | `O(log n)`. |
| `delete(task_id)` | Devuelve la tarea eliminada o `None` si el ID está ausente. | `O(log n)`. |
| `inorder()` | Devuelve una lista de tareas en orden ascendente de ID. | `O(n)`. |
| `len(tree)` | Devuelve el número de tareas indexadas. | `O(1)`. |

Al eliminar un nodo con dos hijos, el árbol sustituye su referencia a la tarea por la del sucesor inorden, que es el nodo con menor ID del subárbol derecho. Después retira el nodo del sucesor y reequilibra los subárboles afectados.

Tras insertar o eliminar, el AVL recalcula alturas y corrige los factores de balance fuera del intervalo de −1 a 1. El factor es la altura del subárbol izquierdo menos la del derecho. Cada rotación reorganiza enlaces y actualiza las alturas locales en `O(1)`.

| Caso | Rotación |
| --- | --- |
| LL | Rotación a la derecha sobre el nodo desequilibrado. |
| RR | Rotación a la izquierda sobre el nodo desequilibrado. |
| LR | Rotación a la izquierda sobre el hijo izquierdo y luego a la derecha sobre el nodo. |
| RL | Rotación a la derecha sobre el hijo derecho y luego a la izquierda sobre el nodo. |

El balance mantiene la altura en `O(log n)`. La inserción y la eliminación recorren un número de niveles proporcional a esa altura y usan `O(log n)` de espacio de pila. Los nodos ocupan `O(n)` de espacio.

## Gestor de tareas

`TaskManager`, en `app.services.task_manager`, guarda las mismas referencias a las tareas activas en dos estructuras. Consulta y lista por ID mediante el AVL, y prioriza mediante el Max-Heap. Utiliza el servicio para actualizar tareas, ya que editar directamente sus objetos `Task` puede invalidar el orden o el índice.

| Operación | Comportamiento | Complejidad temporal en el flujo normal |
| --- | --- | --- |
| `add_task(task)` | Registra la tarea en ambas estructuras. Lanza `ValueError` si el ID ya existe. | `O(log n)` amortizado. |
| `find_task(task_id)` | Busca por ID en el AVL. Devuelve `None` si el ID está ausente. | `O(log n)`. |
| `peek_priority()` | Consulta la tarea prioritaria. Devuelve `None` si la cola está vacía. | `O(1)`. |
| `complete_next()` | Retira la raíz del heap y la elimina del AVL. Devuelve la tarea o `None` si la cola está vacía. | `O(log n)` amortizado. |
| `complete_task(task_id)` | Localiza por ID y retira la tarea de ambas estructuras. Devuelve la tarea o `None` si el ID está ausente. | `O(n)` por la búsqueda lineal en el heap. |
| `update_task(task_id, **changes)` | Crea una tarea validada con el mismo ID y la sustituye en ambas estructuras. Devuelve la nueva tarea o `None` si el ID está ausente. | `O(n)` por la búsqueda lineal en el heap. |
| `list_tasks()` | Devuelve una lista de las tareas activas por ID ascendente. | `O(n)`. |
| `len(manager)` | Devuelve la cantidad de tareas activas. | `O(1)`. |

`update_task` acepta como argumentos nombrados `description`, `priority`, `due_date` y `category`. Los campos omitidos conservan su valor. Los cambios se validan antes de escribir. Un ID duplicado o ausente y los errores de validación se resuelven antes de modificar las estructuras.

Si falla una escritura, el gestor usa el índice y la tarea original para reconstruir el heap y, cuando la clave afectada cambió en el índice, también reconstruye el AVL. Después propaga el error. Esta recuperación ante un fallo aislado cuesta hasta `O(n log n)` de tiempo y `O(n)` de espacio temporal.

## Pruebas

Desde la raíz del proyecto, ejecuta toda la suite con `unittest`:

```powershell
python -m unittest discover -v
```

## Arquitectura prevista

| Ruta | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada. Muestra el mensaje inicial y, más adelante, iniciará la aplicación de escritorio. |
| `app/` | Paquete principal de la aplicación. |
| `app/models/` | Modelos del dominio, incluida la clase `Task`. |
| `app/structures/` | Max-Heap para ordenar las tareas por prioridad y árbol AVL para localizarlas por identificador. |
| `app/services/` | Gestor que coordina las operaciones y mantiene sincronizados el Max-Heap y el AVL. |
| `app/ui/` | Futura interfaz de escritorio con Tkinter. Delegará las operaciones en los servicios. |
| `tests/` | Pruebas del modelo, de ambas estructuras y del gestor integrado. |
