# ADA-Gestor-Tareas

Aplicación de escritorio para registrar, buscar, actualizar y completar tareas. Integra un **Max-Heap** para atender la tarea de mayor prioridad y un **árbol AVL** para consultar tareas por identificador.

## Objetivos

- Implementar manualmente una cola de prioridad y un índice balanceado por ID.
- Mantener sincronizadas ambas estructuras al registrar, editar y completar tareas.
- Separar el modelo, las estructuras, el servicio y la interfaz, y verificar su comportamiento con pruebas automatizadas.

## Requisitos y ejecución en Windows

- Git para clonar el repositorio y Python 3 con Tcl/Tk para ejecutar la aplicación. Verificado con Python 3.12.6 y Tcl/Tk 8.6.13 en Windows.
- Una sesión gráfica para abrir la ventana. La interfaz usa `tkinter` y sus widgets `ttk`. Las pruebas usan `unittest`. Todas son herramientas de la biblioteca estándar.

Abre PowerShell y ejecuta:

```powershell
git clone https://github.com/danimedia6/ADA-Gestor-Tareas.git
Set-Location ADA-Gestor-Tareas
python --version
python -m tkinter
```

Cierra la ventana de prueba de Tkinter y abre la aplicación desde la misma carpeta:

```powershell
python main.py
```

## Uso de la aplicación

- **Registrar tarea.** Introduce el ID, la descripción, la prioridad y el vencimiento. Deja la categoría vacía para usar `General`.
- **Buscar y editar.** Usa **Buscar por ID** o selecciona una fila. El formulario carga sus datos y fija el ID. Pulsa **Guardar cambios** para actualizar la tarea o **Nueva tarea** para volver al modo de registro.
- **Completar.** Usa **Completar seleccionada** para retirar la fila elegida de las tareas activas o **Completar prioritaria** para retirar la primera de la cola.

La tabla muestra las tareas activas en orden ascendente por ID. El resumen muestra el total y la próxima tarea prioritaria. Al fallar el registro o la actualización, el formulario muestra un diálogo de error y deja el mensaje en la barra inferior. Las entradas inválidas conservan las tareas y el contador.

### Ejemplo con tres tareas

Con la ventana vacía, registra estas tareas en el orden de la tabla:

| ID | Descripción | Prioridad | Vencimiento | Categoría |
| --- | --- | --- | --- | --- |
| 103 | Preparar diapositivas | Alta | 2026-12-20 | Estudio |
| 102 | Revisar el informe | Alta | 2026-12-18 | Estudio |
| 101 | Entregar el informe | Alta | 2026-12-18 | Estudio |

El contador muestra **3** y el resumen señala la tarea **101**. Pulsa **Completar prioritaria** tres veces. La aplicación completa las tareas **101 → 102 → 103**, primero por vencimiento y luego por ID en las dos que comparten fecha. El contador termina en **0**.

## Arquitectura

| Componente | Responsabilidad |
| --- | --- |
| [`main.py`](main.py) | Crea `TaskManager`, abre la ventana de Tkinter e inicia el bucle de eventos. |
| [`app/models/task.py`](app/models/task.py) | Define `Task` y valida sus campos. |
| [`app/structures/max_heap.py`](app/structures/max_heap.py) | Cola binaria de prioridad implementada sobre una lista de Python. |
| [`app/structures/avl_tree.py`](app/structures/avl_tree.py) | Árbol de búsqueda balanceado con `Task.id` como clave. |
| [`app/services/task_manager.py`](app/services/task_manager.py) | Coordina el AVL y el heap y mantiene las mismas referencias a tareas en ambos. |
| [`app/ui/main_window.py`](app/ui/main_window.py) | Formulario, tabla `ttk.Treeview`, resumen y mensajes. Invoca las operaciones públicas del gestor. |
| [`tests/`](tests/) | Pruebas del modelo, las estructuras, el gestor y la presentación. |

### Modelo `Task`

| Campo | Regla |
| --- | --- |
| `id` | Entero positivo. El gestor exige que sea único entre las tareas activas. |
| `description` | Cadena con al menos un carácter distinto de un espacio en blanco. |
| `priority` | `Alta`, `Media` o `Baja`. |
| `due_date` | Una fecha válida. Acepta `datetime.date` o una cadena en formato `AAAA-MM-DD`, normalizada a `datetime.date`. |
| `category` | Cadena. Valor predeterminado `General`. |

`Task` lanza `TypeError` para tipos incorrectos y `ValueError` para valores o formatos inválidos. `TaskManager` rechaza duplicados con `ValueError`.

### Max-Heap

La precedencia es `Alta > Media > Baja`. Si hay empate, vence primero la fecha más próxima y, si coincide la fecha, el ID menor. `push()` ajusta la posición hacia arriba. `pop()` extrae la raíz, la reemplaza con el último elemento y reajusta hacia abajo. `remove(task_id)` busca el ID linealmente y reajusta en la dirección necesaria. `peek()` y `pop()` lanzan `IndexError` cuando el heap está vacío.

### Árbol AVL

Cada nodo almacena la tarea, sus hijos y su altura. El árbol actualiza las alturas y corrige los desequilibrios al insertar y eliminar. Cuando se elimina un nodo con dos hijos, usa su sucesor inorden. `inorder()` devuelve las tareas por ID ascendente.

| Caso | Rotación sobre el subárbol desequilibrado |
| --- | --- |
| LL | Derecha sobre el nodo. |
| RR | Izquierda sobre el nodo. |
| LR | Izquierda sobre el hijo izquierdo y luego derecha sobre el nodo. |
| RL | Derecha sobre el hijo derecho y luego izquierda sobre el nodo. |

### Integración con `TaskManager`

`add_task()` registra en ambas estructuras. `find_task()` y `list_tasks()` consultan el AVL, mientras que `peek_priority()` consulta el heap. `complete_task()` y `complete_next()` retiran la tarea de ambas estructuras. `update_task()` valida una nueva instancia de `Task` con el mismo ID antes de sustituirla. Para mantener el orden de las estructuras, realiza los cambios a través del gestor.

Las operaciones de consulta, actualización y completado devuelven `None` si la tarea solicitada está ausente o, en las operaciones por prioridad, si la cola está vacía. Ante un fallo aislado de escritura, el gestor usa el índice y la tarea original para recuperar las estructuras afectadas y propaga el error.

## Complejidades

`n` es la cantidad de tareas activas. Los costes de escritura del gestor corresponden al flujo normal.

| Componente | Operaciones | Tiempo |
| --- | --- | --- |
| Max-Heap | `push()`, `pop()` | `O(log n)` amortizado |
| Max-Heap | `peek()`, `is_empty()`, `len(heap)` | `O(1)` |
| Max-Heap | `remove(task_id)` | `O(n)` por búsqueda lineal |
| AVL | `insert()`, `search()`, `delete()` | `O(log n)` |
| AVL | Rotación individual, `len(tree)` | `O(1)` |
| AVL | `inorder()` | `O(n)` |
| Gestor | `add_task()`, `complete_next()` | `O(log n)` amortizado |
| Gestor | `find_task()` | `O(log n)` |
| Gestor | `complete_task()`, `update_task()` | `O(n)` por búsqueda lineal en el heap |
| Gestor | `peek_priority()`, `len(manager)` | `O(1)` |
| Gestor | `list_tasks()` | `O(n)` |
| Interfaz | Reconstrucción de la tabla tras un cambio | `O(n)` filas |

Las estructuras ocupan `O(n)` de espacio. El heap usa `O(1)` de espacio auxiliar para reajustar sus elementos y el AVL usa `O(log n)` de pila en inserción y eliminación. La recuperación de un fallo de escritura puede costar hasta `O(n log n)` de tiempo y `O(n)` de espacio temporal.

## Pruebas

Desde la raíz del repositorio, ejecuta:

```powershell
python -m unittest discover -v
```

| Archivo | Casos cubiertos |
| --- | --- |
| [`test_task.py`](tests/test_task.py) | Datos válidos, tipos incorrectos, IDs no positivos, descripciones vacías, prioridades y fechas inválidas. |
| [`test_max_heap.py`](tests/test_max_heap.py) | Orden de prioridad, desempates, extracción en vacío, eliminación por ID y propiedad del heap. |
| [`test_avl_tree.py`](tests/test_avl_tree.py) | Duplicados, búsquedas, eliminaciones, recorrido ordenado, alturas, balance y rotaciones LL, RR, LR y RL tras inserción y eliminación. |
| [`test_task_manager.py`](tests/test_task_manager.py) | Registro, consulta, completado, actualización, consistencia de ambas estructuras y recuperación ante fallos simulados. |
| [`test_main_window.py`](tests/test_main_window.py) | Acciones del formulario, selección, resumen, diálogos de validación y conservación de datos. Usa Tcl y un sustituto de la tabla para ejecutarse sin pantalla. |

## Almacenamiento

Las tareas viven en memoria durante la sesión. Al cerrar y volver a abrir la aplicación, la lista empieza vacía.
