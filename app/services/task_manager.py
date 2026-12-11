"""Coordina el índice por ID y la cola de prioridad de las tareas activas."""

from contextlib import contextmanager
from dataclasses import replace
from typing import Any, Iterator, List, Optional

from app.models.task import Task
from app.structures.avl_tree import AVLTree
from app.structures.max_heap import MaxHeap


class TaskManager:
    """Mantiene las mismas referencias de tareas en el AVL y el Max-Heap."""

    def __init__(self) -> None:
        self._avl = AVLTree()
        self._heap = MaxHeap()

    def add_task(self, task: Task) -> None:
        """Registra una tarea. Un ID duplicado genera ValueError."""
        if self.find_task(task.id) is not None:
            raise ValueError(f"Ya existe una tarea con el ID {task.id}.")
        with self._preserve_task(task.id, None):
            self._heap.push(task)
            self._avl.insert(task)

    def find_task(self, task_id: int) -> Optional[Task]:
        """Busca la tarea por ID o devuelve None si está ausente."""
        return self._avl.search(task_id)

    def peek_priority(self) -> Optional[Task]:
        """Consulta la tarea prioritaria o devuelve None si la cola está vacía."""
        return None if self._heap.is_empty() else self._heap.peek()

    def complete_next(self) -> Optional[Task]:
        """Retira la tarea prioritaria o devuelve None si la cola está vacía."""
        task = self.peek_priority()
        if task is None:
            return None
        with self._preserve_task(task.id, task):
            if self._heap.pop() is not task:
                raise RuntimeError("La tarea extraída no coincide con la raíz consultada.")
            self._delete_from_index(task)
        return task

    def complete_task(self, task_id: int) -> Optional[Task]:
        """Retira la tarea con el ID indicado o devuelve None si está ausente."""
        task = self.find_task(task_id)
        if task is None:
            return None
        with self._preserve_task(task_id, task):
            self._remove_from_heap(task)
            self._delete_from_index(task)
        return task

    def update_task(self, task_id: int, **changes: Any) -> Optional[Task]:
        """Reemplaza una tarea con valores nuevos para sus campos editables."""
        original = self.find_task(task_id)
        if original is None:
            return None
        if "id" in changes:
            raise TypeError("El ID de una tarea no se puede actualizar.")
        updated = replace(original, **changes)

        with self._preserve_task(task_id, original):
            self._remove_from_heap(original)
            self._heap.push(updated)
            self._delete_from_index(original)
            self._avl.insert(updated)
        return updated

    def list_tasks(self) -> List[Task]:
        """Devuelve las tareas activas por ID ascendente."""
        return self._avl.inorder()

    def __len__(self) -> int:
        return len(self._avl)

    def _remove_from_heap(self, task: Task) -> None:
        if self._heap.remove(task.id) is not task:
            raise RuntimeError(f"El montículo no coincide con el índice para el ID {task.id}.")

    def _delete_from_index(self, task: Task) -> None:
        if self._avl.delete(task.id) is not task:
            raise RuntimeError(f"El índice no coincide con el montículo para el ID {task.id}.")

    @contextmanager
    def _preserve_task(self, task_id: int, original: Optional[Task]) -> Iterator[None]:
        try:
            yield
        except Exception:
            self._restore(task_id, original)
            raise

    def _restore(self, task_id: int, original: Optional[Task]) -> None:
        # Solo esta clave puede haber cambiado en el índice durante la operación.
        index_changed = self._avl.search(task_id) is not original
        heap = MaxHeap()
        index = AVLTree() if index_changed else self._avl
        for task in self._avl.inorder():
            if index_changed and task.id == task_id:
                continue
            heap.push(task)
            if index_changed:
                index.insert(task)
        if index_changed and original is not None:
            heap.push(original)
            index.insert(original)
        self._heap, self._avl = heap, index
