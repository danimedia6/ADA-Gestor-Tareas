"""Árbol AVL para indexar tareas por identificador."""

from dataclasses import dataclass
from typing import List, Optional, Tuple

from app.models.task import Task


@dataclass
class _Node:
    task: Task
    left: Optional["_Node"] = None
    right: Optional["_Node"] = None
    height: int = 1


def _height(node: Optional[_Node]) -> int:
    return node.height if node is not None else 0


def _update_height(node: _Node) -> None:
    node.height = 1 + max(_height(node.left), _height(node.right))


def _balance_factor(node: _Node) -> int:
    return _height(node.left) - _height(node.right)


def _rotate_left(node: _Node) -> _Node:
    pivot = node.right
    assert pivot is not None
    node.right = pivot.left
    pivot.left = node
    _update_height(node)
    _update_height(pivot)
    return pivot


def _rotate_right(node: _Node) -> _Node:
    pivot = node.left
    assert pivot is not None
    node.left = pivot.right
    pivot.right = node
    _update_height(node)
    _update_height(pivot)
    return pivot


def _rebalance(node: _Node) -> _Node:
    _update_height(node)
    balance = _balance_factor(node)
    if balance > 1:
        assert node.left is not None
        if _balance_factor(node.left) < 0:
            node.left = _rotate_left(node.left)
        return _rotate_right(node)
    if balance < -1:
        assert node.right is not None
        if _balance_factor(node.right) > 0:
            node.right = _rotate_right(node.right)
        return _rotate_left(node)
    return node


def _insert(node: Optional[_Node], task: Task) -> _Node:
    if node is None:
        return _Node(task)
    if task.id < node.task.id:
        node.left = _insert(node.left, task)
    elif task.id > node.task.id:
        node.right = _insert(node.right, task)
    else:
        raise ValueError(f"Ya existe una tarea con el ID {task.id}.")
    return _rebalance(node)


def _pop_min(node: _Node) -> Tuple[Optional[_Node], Task]:
    """Extrae la tarea de menor ID y devuelve la nueva raíz del subárbol."""
    if node.left is None:
        return node.right, node.task
    node.left, task = _pop_min(node.left)
    return _rebalance(node), task


def _delete(node: Optional[_Node], task_id: int) -> Tuple[Optional[_Node], Optional[Task]]:
    if node is None:
        return None, None
    if task_id < node.task.id:
        node.left, removed = _delete(node.left, task_id)
    elif task_id > node.task.id:
        node.right, removed = _delete(node.right, task_id)
    else:
        removed = node.task
        if node.left is None:
            return node.right, removed
        if node.right is None:
            return node.left, removed
        node.right, node.task = _pop_min(node.right)
    return _rebalance(node), removed


class AVLTree:
    """Indexa tareas por ID, que debe conservarse mientras estén en el árbol."""

    def __init__(self) -> None:
        self._root: Optional[_Node] = None
        self._size = 0

    def insert(self, task: Task) -> None:
        """Inserta una tarea o lanza ValueError si su ID ya existe."""
        self._root = _insert(self._root, task)
        self._size += 1

    def search(self, task_id: int) -> Optional[Task]:
        """Devuelve la tarea con el ID indicado, o None si está ausente."""
        node = self._root
        while node is not None:
            if task_id == node.task.id:
                return node.task
            node = node.left if task_id < node.task.id else node.right
        return None

    def delete(self, task_id: int) -> Optional[Task]:
        """Extrae la tarea con el ID indicado, o devuelve None si está ausente."""
        self._root, removed = _delete(self._root, task_id)
        if removed is not None:
            self._size -= 1
        return removed

    def inorder(self) -> List[Task]:
        """Devuelve las tareas en orden ascendente de ID."""
        tasks: List[Task] = []

        def visit(node: Optional[_Node]) -> None:
            if node is not None:
                visit(node.left)
                tasks.append(node.task)
                visit(node.right)

        visit(self._root)
        return tasks

    def __len__(self) -> int:
        """Devuelve el número de tareas indexadas."""
        return self._size
