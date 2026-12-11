"""Pruebas de la cola de prioridad de tareas."""

import unittest

from app.models.task import Task
from app.structures.max_heap import MaxHeap


def make_task(task_id, priority, due_date="2026-12-18"):
    return Task(task_id, f"Tarea {task_id}", priority, due_date)


class MaxHeapTest(unittest.TestCase):
    def setUp(self):
        self.heap = MaxHeap()

    def assert_heap_property(self):
        # Una clave menor en este orden representa mayor precedencia.
        priority_order = ("Alta", "Media", "Baja")
        keys = [
            (priority_order.index(task.priority), task.due_date, task.id)
            for task in self.heap._tasks
        ]
        for child in range(1, len(keys)):
            parent = (child - 1) // 2
            self.assertLessEqual(keys[parent], keys[child])

    def test_push_peek_and_pop_one_task(self):
        task = make_task(1, "Alta")
        self.heap.push(task)

        self.assertFalse(self.heap.is_empty())
        self.assertEqual(len(self.heap), 1)
        self.assertIs(self.heap.peek(), task)
        self.assertEqual(len(self.heap), 1)
        self.assertIs(self.heap.pop(), task)
        self.assertTrue(self.heap.is_empty())
        self.assertEqual(len(self.heap), 0)

    def test_priority_precedes_due_date_and_id(self):
        low = make_task(1, "Baja", "2026-12-11")
        high = make_task(3, "Alta", "2026-12-13")
        medium = make_task(2, "Media", "2026-12-12")
        for task in (low, high, medium):
            self.heap.push(task)

        self.assertEqual([self.heap.pop() for _ in range(3)], [high, medium, low])

    def test_earliest_date_then_lowest_id_break_ties(self):
        later = make_task(1, "Alta", "2026-12-19")
        earlier_high_id = make_task(3, "Alta")
        earlier_low_id = make_task(2, "Alta")
        for task in (later, earlier_high_id, earlier_low_id):
            self.heap.push(task)

        self.assertEqual(
            [self.heap.pop() for _ in range(3)],
            [earlier_low_id, earlier_high_id, later],
        )

    def test_empty_heap_raises_index_error(self):
        for task in (None, make_task(1, "Media")):
            if task is not None:
                self.heap.push(task)
                self.heap.pop()
            self.assertTrue(self.heap.is_empty())
            self.assertEqual(len(self.heap), 0)
            with self.assertRaises(IndexError):
                self.heap.peek()
            with self.assertRaises(IndexError):
                self.heap.pop()

    def test_remove_rebalances_in_both_directions(self):
        cases = (((1, 5, 2, 6, 7, 3, 4), 6), ((1, 2, 3, 4, 5, 6, 7), 2))
        for order, removed_id in cases:
            with self.subTest(removed_id=removed_id):
                self.heap = MaxHeap()
                tasks = {task_id: make_task(task_id, "Media") for task_id in order}
                for task in tasks.values():
                    self.heap.push(task)

                self.assertIs(self.heap.remove(removed_id), tasks.pop(removed_id))
                self.assertEqual(self.heap._tasks[1].id, 4)
                self.assert_heap_property()
                for task_id in sorted(tasks):
                    self.assertIs(self.heap.pop(), tasks[task_id])
                    self.assert_heap_property()

    def test_remove_missing_id_or_last_position(self):
        self.assertIsNone(self.heap.remove(10))
        top = make_task(1, "Alta")
        last = make_task(2, "Baja")
        self.heap.push(top)
        self.heap.push(last)

        self.assertIsNone(self.heap.remove(10))
        self.assertEqual(len(self.heap), 2)
        self.assertIs(self.heap.remove(last.id), last)
        self.assertIs(self.heap.peek(), top)
        self.assertIs(self.heap.remove(top.id), top)
        self.assertTrue(self.heap.is_empty())

    def test_heap_property_after_each_mixed_operation(self):
        for task in (
            make_task(8, "Baja"),
            make_task(4, "Media"),
            make_task(6, "Alta"),
            make_task(5, "Alta", "2026-12-17"),
            make_task(3, "Alta"),
            make_task(2, "Media"),
            make_task(7, "Baja", "2026-12-17"),
        ):
            self.heap.push(task)
            self.assert_heap_property()

        self.assertEqual(self.heap.pop().id, 5)
        self.assert_heap_property()
        self.heap.push(make_task(1, "Media"))
        self.assert_heap_property()

        for extracted, expected_id in enumerate((3, 6, 1, 2, 4, 7, 8), start=1):
            self.assertEqual(self.heap.peek().id, expected_id)
            self.assertEqual(self.heap.pop().id, expected_id)
            self.assertEqual(len(self.heap), 7 - extracted)
            self.assert_heap_property()
