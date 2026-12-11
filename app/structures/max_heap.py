"""Cola de prioridad de tareas mediante un Max-Heap binario."""

from datetime import date
from typing import List, Tuple, cast

from app.models.task import Task


_PRIORITY_RANK = {"Alta": 3, "Media": 2, "Baja": 1}


def _priority_key(task: Task) -> Tuple[int, int, int]:
    # Task normaliza la fecha a datetime.date durante su construcción.
    due_date = cast(date, task.due_date)
    return _PRIORITY_RANK[task.priority], -due_date.toordinal(), -task.id


class MaxHeap:
    """Mantiene la tarea más prioritaria en la raíz de una lista binaria.

    La prioridad, la fecha y el ID deben conservar su valor mientras la
    tarea esté en el montículo.
    """

    def __init__(self) -> None:
        self._tasks: List[Task] = []

    def push(self, task: Task) -> None:
        """Inserta la tarea y la desplaza hacia arriba mientras supere a su padre."""
        tasks = self._tasks
        tasks.append(task)
        index = len(tasks) - 1
        task_key = _priority_key(task)
        while index > 0:
            parent = (index - 1) // 2
            if task_key <= _priority_key(tasks[parent]):
                break
            tasks[index], tasks[parent] = tasks[parent], tasks[index]
            index = parent

    def peek(self) -> Task:
        """Devuelve la raíz sin modificar el montículo o lanza IndexError si está vacío."""
        if self.is_empty():
            raise IndexError("El montículo está vacío.")
        return self._tasks[0]

    def pop(self) -> Task:
        """Extrae la raíz o lanza IndexError si el montículo está vacío."""
        top = self.peek()
        tasks = self._tasks
        last = tasks.pop()
        if not tasks:
            return top

        tasks[0] = last
        index = 0
        size = len(tasks)
        last_key = _priority_key(last)
        while index < size // 2:
            left = 2 * index + 1
            right = left + 1
            child = left
            if right < size and _priority_key(tasks[right]) > _priority_key(tasks[left]):
                child = right
            if last_key >= _priority_key(tasks[child]):
                break
            tasks[index], tasks[child] = tasks[child], tasks[index]
            index = child

        return top

    def is_empty(self) -> bool:
        """Indica si el montículo está vacío."""
        return not self._tasks

    def __len__(self) -> int:
        """Devuelve el número de tareas almacenadas."""
        return len(self._tasks)
