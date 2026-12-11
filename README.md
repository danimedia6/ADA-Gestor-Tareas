# ADA-Gestor-Tareas

Proyecto académico en Python 3 para desarrollar un gestor de tareas de escritorio. La FASE 0 establece la estructura del proyecto y su punto de entrada. La FASE 1 incorpora el modelo de datos y sus validaciones.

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
| `app/structures/` | Implementaciones manuales del Max-Heap y del árbol AVL. El heap ordenará las tareas por prioridad y el AVL permitirá localizarlas por identificador. |
| `app/services/` | Lógica de negocio. Coordinará las operaciones sobre las tareas y mantendrá sincronizados el heap y el índice AVL. |
| `app/ui/` | Futura interfaz de escritorio con Tkinter. Delegará las operaciones en los servicios. |
| `tests/` | Pruebas unitarias del modelo y espacio para las pruebas de las siguientes fases. |
