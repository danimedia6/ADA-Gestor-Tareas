# ADA-Gestor-Tareas

Proyecto académico en Python 3 para desarrollar un gestor de tareas de escritorio. La FASE 0 establece la estructura del proyecto y su punto de entrada. La FASE 1 incorpora el modelo de datos y sus validaciones. La FASE 2 añade la cola de prioridad mediante un Max-Heap.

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
| `is_empty()` y `len(heap)` | Consultan si el montículo está vacío y cuántas tareas contiene. | `O(1)`. |

Las reorganizaciones recorren como máximo la altura del montículo. La lista ocupa `O(n)` de espacio para `n` tareas y cada operación usa `O(1)` de espacio auxiliar. `peek()` y `pop()` lanzan `IndexError` si el montículo está vacío.

Conserva la prioridad, la fecha y el ID de cada tarea mientras esté en el montículo. Modificar esos campos directamente puede invalidar el orden.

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
| `app/structures/` | Max-Heap para ordenar las tareas por prioridad. El futuro árbol AVL permitirá localizarlas por identificador. |
| `app/services/` | Lógica de negocio. Coordinará las operaciones sobre las tareas y mantendrá sincronizados el heap y el índice AVL. |
| `app/ui/` | Futura interfaz de escritorio con Tkinter. Delegará las operaciones en los servicios. |
| `tests/` | Pruebas unitarias del modelo `Task` y del `MaxHeap`. |
