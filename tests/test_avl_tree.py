"""Pruebas de la indexación de tareas mediante un árbol AVL."""

import unittest
from dataclasses import asdict

from app.models.task import Task
from app.structures.avl_tree import AVLTree


def make_task(task_id):
    return Task(task_id, f"Tarea {task_id}", "Media", "2026-12-18")


class AVLTreeTest(unittest.TestCase):
    def setUp(self):
        self.tree = AVLTree()

    def assert_tree(self, expected_ids):
        def visit(node, lower_id, upper_id):
            if node is None:
                return 0, 0
            task_id = node.task.id
            self.assertLess(lower_id, task_id)
            self.assertLess(task_id, upper_id)
            left_height, left_count = visit(node.left, lower_id, task_id)
            right_height, right_count = visit(node.right, task_id, upper_id)
            height = 1 + max(left_height, right_height)
            self.assertEqual(node.height, height, f"Altura del nodo {task_id}")
            self.assertLessEqual(abs(left_height - right_height), 1, f"Balance del nodo {task_id}")
            return height, left_count + right_count + 1

        _, count = visit(self.tree._root, float("-inf"), float("inf"))
        self.assertEqual(count, len(expected_ids))
        self.assertEqual(len(self.tree), count)
        self.assertEqual([task.id for task in self.tree.inorder()], list(expected_ids))

    def insert_tasks(self, task_ids):
        tasks = {}
        for task_id in task_ids:
            task = make_task(task_id)
            self.tree.insert(task)
            tasks[task_id] = task
            self.assert_tree(sorted(tasks))
        return tasks

    def test_empty_tree(self):
        self.assert_tree([])
        self.assertIsNone(self.tree.search(1))
        self.assertIsNone(self.tree.delete(1))
        self.assert_tree([])

    def test_insert_search_and_inorder(self):
        tasks = self.insert_tasks((20, 30, 10, 25))
        for task_id, task in tasks.items():
            with self.subTest(task_id=task_id):
                self.assertIs(self.tree.search(task_id), task)
        self.assertEqual(self.tree.inorder(), [tasks[10], tasks[20], tasks[25], tasks[30]])

    def test_duplicate_id_preserves_existing_task_and_size(self):
        tasks = self.insert_tasks((20, 10, 30))
        duplicate = Task(10, "Otro contenido", "Alta", "2026-12-11")
        with self.assertRaises(ValueError):
            self.tree.insert(duplicate)
        self.assertIs(self.tree.search(10), tasks[10])
        self.assert_tree([10, 20, 30])

    def test_missing_id_in_nonempty_tree(self):
        self.insert_tasks((20, 10, 30))
        self.assertIsNone(self.tree.search(25))
        self.assertIsNone(self.tree.delete(25))
        self.assert_tree([10, 20, 30])

    def test_four_rotations_after_insert(self):
        cases = (
            ("LL", (30, 20, 10)),
            ("RR", (10, 20, 30)),
            ("LR", (30, 10, 20)),
            ("RL", (10, 30, 20)),
        )
        for rotation, task_ids in cases:
            with self.subTest(rotation=rotation):
                self.tree = AVLTree()
                self.insert_tasks(task_ids)
                self.assertEqual(self.tree._root.task.id, 20)
                self.assertEqual(self.tree._root.left.task.id, 10)
                self.assertEqual(self.tree._root.right.task.id, 30)

    def test_delete_leaf(self):
        tasks = self.insert_tasks((20, 10, 30))
        self.assertIs(self.tree.delete(10), tasks[10])
        self.assertIsNone(self.tree.search(10))
        self.assert_tree([20, 30])

    def test_delete_node_with_one_child(self):
        tasks = self.insert_tasks((20, 10, 30, 25))
        self.assertIs(self.tree.delete(30), tasks[30])
        self.assertIs(self.tree._root.right.task, tasks[25])
        self.assert_tree([10, 20, 25])

    def test_delete_root_with_two_children_uses_inorder_successor(self):
        tasks = self.insert_tasks((40, 20, 60, 10, 30, 50, 70, 55))
        original_fields = {task_id: asdict(task) for task_id, task in tasks.items()}

        self.assertIs(self.tree.delete(40), tasks[40])
        self.assertIs(self.tree._root.task, tasks[50])
        self.assertIsNone(self.tree.search(40))
        self.assert_tree([10, 20, 30, 50, 55, 60, 70])
        for task_id in (10, 20, 30, 50, 55, 60, 70):
            self.assertIs(self.tree.search(task_id), tasks[task_id])
        self.assertEqual({task_id: asdict(task) for task_id, task in tasks.items()}, original_fields)

    def test_delete_root_with_one_child_and_then_last_task(self):
        tasks = self.insert_tasks((20, 30))
        self.assertIs(self.tree.delete(20), tasks[20])
        self.assertIs(self.tree._root.task, tasks[30])
        self.assert_tree([30])
        self.assertIs(self.tree.delete(30), tasks[30])
        self.assert_tree([])

    def test_four_rotations_after_delete(self):
        cases = (
            ("LL", (30, 20, 40, 10, 25), 40, 20),
            ("RR", (30, 20, 40, 35, 50), 20, 40),
            ("LR", (30, 20, 40, 25), 40, 25),
            ("RL", (30, 20, 40, 35), 20, 35),
        )
        for rotation, task_ids, removed_id, root_id in cases:
            with self.subTest(rotation=rotation):
                self.tree = AVLTree()
                tasks = self.insert_tasks(task_ids)
                self.assertIs(self.tree.delete(removed_id), tasks.pop(removed_id))
                self.assertEqual(self.tree._root.task.id, root_id)
                self.assert_tree(sorted(tasks))

    def test_mixed_operations_preserve_order_height_and_balance(self):
        tasks = self.insert_tasks(range(1, 41))
        for task_id in range(2, 41, 2):
            new_id = task_id + 40
            self.assertIs(self.tree.delete(task_id), tasks.pop(task_id))
            self.assert_tree(sorted(tasks))
            tasks[new_id] = make_task(new_id)
            self.tree.insert(tasks[new_id])
            self.assert_tree(sorted(tasks))

        for task_id in sorted(tasks, reverse=True):
            self.assertIs(self.tree.delete(task_id), tasks.pop(task_id))
            self.assert_tree(sorted(tasks))
