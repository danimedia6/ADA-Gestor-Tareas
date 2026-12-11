# ADA-Gestor-Tareas

Proyecto académico en Python 3 para desarrollar un gestor de tareas de escritorio. La FASE 0 establece la estructura del proyecto y un punto de entrada que muestra un mensaje de bienvenida en consola.

## Ejecución

Desde la raíz del proyecto, ejecuta:

```powershell
python main.py
```

Esta fase utiliza únicamente Python 3 y su biblioteca estándar.

## Arquitectura prevista

| Ruta | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada. En esta fase muestra el mensaje inicial y, más adelante, iniciará la aplicación de escritorio. |
| `app/` | Paquete principal de la aplicación. |
| `app/models/` | Modelos del dominio, incluida la futura representación de una tarea. |
| `app/structures/` | Implementaciones manuales del Max-Heap y del árbol AVL. El heap ordenará las tareas por prioridad y el AVL permitirá localizarlas por identificador. |
| `app/services/` | Lógica de negocio. Coordinará las operaciones sobre las tareas y mantendrá sincronizados el heap y el índice AVL. |
| `app/ui/` | Futura interfaz de escritorio con Tkinter. Delegará las operaciones en los servicios. |
| `tests/` | Espacio para las pruebas de las siguientes fases. |
