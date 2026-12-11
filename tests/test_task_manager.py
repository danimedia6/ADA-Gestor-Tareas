"""Pruebas de la coordinación entre el índice y la cola de prioridad."""

from datetime import date
import unittest
from unittest.mock import patch

from app.models.task import Task
from app.services.task_manager import TaskManager


def make_task(task_id, priority="Media", due_date="2026-12-18"):
    return Task(task_id, f"Tarea {task_id}", priority, due_date)


class TaskManagerTest(unittest.TestCase):
    def setUp(self):
        self.manager = TaskManager()

    def assert_consistent(self, expected):
        active = self.manager.list_tasks()
        self.assertEqual([task.id for task in active], sorted(expected))
        self.assertEqual(len(self.manager), len(expected))
        queued = self.manager._heap._tasks
        self.assertEqual(len(queued), len(expected))
        self.assertEqual({task.id for task in queued}, set(expected))
        for task in active + queued:
            self.assertIs(task, expected[task.id])
            self.assertIs(self.manager.find_task(task.id), task)

        priority_order = ("Alta", "Media", "Baja")
        keys = [(priority_order.index(task.priority), task.due_date, task.id) for task in queued]
        for child in range(1, len(keys)):
            self.assertLessEqual(keys[(child - 1) // 2], keys[child])
        first = expected[min(keys)[2]] if keys else None
        self.assertIs(self.manager.peek_priority(), first)

    def register(self, *tasks):
        for task in tasks:
            self.manager.add_task(task)
        return {task.id: task for task in tasks}

    def test_register_find_and_list_by_id(self):
        first = make_task(1, "Baja")
        second = make_task(2, "Alta")
        expected = self.register(second, first)
        self.assertIs(self.manager.find_task(1), first)
        self.assertIs(self.manager.peek_priority(), second)
        self.assert_consistent(expected)

    def test_duplicate_is_rejected_without_losing_original(self):
        expected = self.register(make_task(1))
        with self.assertRaises(ValueError):
            self.manager.add_task(make_task(1, "Alta"))
        self.assert_consistent(expected)

    def test_complete_next_uses_all_priority_tie_breaks(self):
        expected = self.register(
            make_task(1, "Baja"), make_task(2, "Alta"),
            make_task(3, "Alta", "2026-12-16"), make_task(4, "Alta", "2026-12-16"),
        )
        for task_id in (3, 4, 2, 1):
            self.assertIs(self.manager.peek_priority(), expected[task_id])
            self.assertIs(self.manager.complete_next(), expected.pop(task_id))
            self.assertIsNone(self.manager.find_task(task_id))
            self.assert_consistent(expected)

    def test_complete_by_id_can_remove_non_root(self):
        expected = self.register(make_task(1, "Alta"), make_task(2), make_task(3, "Baja"))
        self.assertIs(self.manager.complete_task(2), expected.pop(2))
        self.assertIsNone(self.manager.find_task(2))
        self.assert_consistent(expected)

    def test_update_replaces_object_and_repairs_priority(self):
        original = make_task(1, "Baja")
        expected = self.register(original, make_task(2))
        updated = self.manager.update_task(
            1, description="Revisar informe", priority="Alta",
            due_date="2026-12-15", category="Estudio",
        )
        self.assertIsNot(updated, original)
        self.assertEqual(updated, Task(1, "Revisar informe", "Alta", date(2026, 12, 15), "Estudio"))
        self.assertEqual(original, make_task(1, "Baja"))
        self.assertIs(self.manager.peek_priority(), updated)
        expected[1] = updated
        self.assert_consistent(expected)

        expected[1] = self.manager.update_task(1, priority="Baja")
        self.assertEqual(expected[1], Task(1, "Revisar informe", "Baja", date(2026, 12, 15), "Estudio"))
        self.assertIs(self.manager.peek_priority(), expected[2])
        self.assert_consistent(expected)

    def test_updating_only_due_date_changes_priority_order(self):
        expected = self.register(make_task(1), make_task(2))
        self.assertIs(self.manager.peek_priority(), expected[1])
        expected[2] = self.manager.update_task(2, due_date="2026-12-12")
        self.assertIs(self.manager.peek_priority(), expected[2])
        self.assert_consistent(expected)

    def test_invalid_updates_preserve_both_structures(self):
        expected = self.register(make_task(1), make_task(2))
        for changes, error in (
            ({"description": " "}, ValueError), ({"priority": "Urgente"}, ValueError),
            ({"due_date": "2026-02-29"}, ValueError), ({"category": None}, TypeError),
            ({"id": 3}, TypeError), ({"unknown": 3}, TypeError),
        ):
            with self.subTest(changes=changes):
                with self.assertRaises(error):
                    self.manager.update_task(1, **changes)
                self.assert_consistent(expected)

    def test_empty_collection_and_missing_ids(self):
        self.assertIsNone(self.manager.complete_next())
        for tasks in ((), (make_task(1),)):
            expected = self.register(*tasks)
            self.assertIsNone(self.manager.find_task(10))
            self.assertIsNone(self.manager.complete_task(10))
            self.assertIsNone(self.manager.update_task(10, priority="Alta"))
            self.assert_consistent(expected)

    def test_mixed_operations_preserve_consistency(self):
        expected = {}
        for task_id in range(1, 25):
            task = make_task(task_id)
            self.manager.add_task(task)
            expected[task_id] = task
            self.assert_consistent(expected)

        for task_id in range(1, 25, 2):
            expected[task_id] = self.manager.update_task(task_id, priority="Alta")
            self.assert_consistent(expected)
            self.assertIs(self.manager.complete_task(task_id + 1), expected.pop(task_id + 1))
            self.assert_consistent(expected)

        for task_id in list(expected):
            self.assertIs(self.manager.complete_next(), expected.pop(task_id))
            self.assert_consistent(expected)

    def test_recovers_from_failures_before_and_after_structure_writes(self):
        new_task = make_task(3, "Alta")
        operations = (
            ("add_task", (new_task,), {}, ("_heap.push", "_avl.insert")),
            ("complete_next", (), {}, ("_heap.pop", "_avl.delete")),
            ("complete_task", (2,), {}, ("_heap.remove", "_avl.delete")),
            ("update_task", (2,), {"priority": "Alta"},
             ("_heap.remove", "_heap.push", "_avl.delete", "_avl.insert")),
        )
        for operation, args, kwargs, writes in operations:
            for write in writes:
                for after_write in (False, True):
                    with self.subTest(operation=operation, write=write, after_write=after_write):
                        self.manager = TaskManager()
                        expected = self.register(make_task(1, "Alta"), make_task(2))
                        owner, method = write.split(".")
                        structure = getattr(self.manager, owner)
                        original_write = getattr(structure, method)
                        failure = RuntimeError("Fallo simulado")

                        def fail(*method_args):
                            if after_write:
                                original_write(*method_args)
                            raise failure

                        with patch.object(structure, method, side_effect=fail):
                            with self.assertRaises(RuntimeError) as raised:
                                getattr(self.manager, operation)(*args, **kwargs)
                        self.assertIs(raised.exception, failure)
                        self.assert_consistent(expected)

                        self.manager.add_task(new_task)
                        expected[new_task.id] = new_task
                        self.assert_consistent(expected)
