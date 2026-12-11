"""Pruebas unitarias del modelo Task."""

from datetime import date, datetime
import unittest

from app.models.task import Task


class TaskTest(unittest.TestCase):
    def test_valid_task_with_iso_date_and_default_category(self):
        task = Task(1, "Entregar informe", "Alta", "2028-02-29")

        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Entregar informe")
        self.assertEqual(task.priority, "Alta")
        self.assertEqual(task.due_date, date(2028, 2, 29))
        self.assertEqual(task.category, "General")

    def test_valid_task_with_date_object_and_custom_category(self):
        due_date = date(2026, 12, 15)
        for priority in ("Media", "Baja"):
            with self.subTest(priority=priority):
                task = Task(2, "Leer apuntes", priority, due_date, "Estudio")

                self.assertEqual(task.priority, priority)
                self.assertEqual(task.due_date, due_date)
                self.assertEqual(task.category, "Estudio")

    def test_nonpositive_id(self):
        for task_id in (0, -1):
            with self.subTest(task_id=task_id), self.assertRaises(ValueError):
                Task(task_id, "Leer apuntes", "Media", "2026-12-15")

    def test_invalid_id_type(self):
        for task_id in (True, 1.5, "1"):
            with self.subTest(task_id=task_id), self.assertRaises(TypeError):
                Task(task_id, "Leer apuntes", "Media", "2026-12-15")

    def test_empty_description(self):
        for description in ("", " \t\n"):
            with self.subTest(description=description), self.assertRaises(ValueError):
                Task(1, description, "Media", "2026-12-15")

    def test_invalid_description_type(self):
        with self.assertRaises(TypeError):
            Task(1, None, "Media", "2026-12-15")

    def test_incorrect_priority(self):
        for priority in ("Urgente", "alta", ""):
            with self.subTest(priority=priority), self.assertRaises(ValueError):
                Task(1, "Leer apuntes", priority, "2026-12-15")

    def test_invalid_priority_type(self):
        with self.assertRaises(TypeError):
            Task(1, "Leer apuntes", 1, "2026-12-15")

    def test_impossible_due_date(self):
        with self.assertRaises(ValueError):
            Task(1, "Leer apuntes", "Media", "2026-02-29")

    def test_invalid_due_date_format(self):
        for due_date in ("15/12/2026", "20261215", "2026-W51-2", "2026-12-15 "):
            with self.subTest(due_date=due_date), self.assertRaises(ValueError):
                Task(1, "Leer apuntes", "Media", due_date)

    def test_invalid_due_date_type(self):
        for due_date in (None, 20261215, datetime(2026, 12, 15)):
            with self.subTest(due_date=due_date), self.assertRaises(TypeError):
                Task(1, "Leer apuntes", "Media", due_date)

    def test_invalid_category_type(self):
        with self.assertRaises(TypeError):
            Task(1, "Leer apuntes", "Media", "2026-12-15", 1)
