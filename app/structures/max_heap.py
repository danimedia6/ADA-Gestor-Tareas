"""Cola de prioridad de tareas mediante un Max-Heap binario."""

from datetime import date
from typing import List, Optional, Tuple, cast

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
        task_key = _priority_key(task)
        self._tasks.append(task)
        self._sift_up(len(self._tasks) - 1, task_key)

    def _sift_up(self, index: int, task_key: Tuple[int, int, int]) -> None:
        tasks = self._tasks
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
        self.peek()
        return self._remove_at(0)

    def remove(self, task_id: int) -> Optional[Task]:
        """Extrae la primera coincidencia del ID, o devuelve None si está ausente."""
        for index, task in enumerate(self._tasks):
            if task.id == task_id:
                return self._remove_at(index)
        return None

    def _remove_at(self, index: int) -> Task:
        tasks = self._tasks
        removed = tasks[index]
        last = tasks.pop()
        if index == len(tasks):
            return removed

        last_key = _priority_key(last)
        tasks[index] = last
        if index > 0 and last_key > _priority_key(tasks[(index - 1) // 2]):
            self._sift_up(index, last_key)
        else:
            self._sift_down(index, last_key)
        return removed

    def _sift_down(self, index: int, last_key: Tuple[int, int, int]) -> None:
        tasks = self._tasks
        size = len(tasks)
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

    def is_empty(self) -> bool:
        """Indica si el montículo está vacío."""
        return not self._tasks

    def __len__(self) -> int:
        """Devuelve el número de tareas almacenadas."""
        return len(self._tasks)
