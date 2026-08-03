from __future__ import annotations

import ast
from pathlib import Path
from typing import Optional

from django.test import SimpleTestCase


class LocustFileTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project_root = Path(__file__).resolve().parents[1]
        cls.locustfile = cls.project_root / 'locustfile.py'
        if not cls.locustfile.exists():
            raise FileNotFoundError(f'Missing file: {cls.locustfile}')
        cls.source = cls.locustfile.read_text(encoding='utf-8')
        cls.tree = ast.parse(cls.source, filename=str(cls.locustfile))

    def _get_class(self, name: str) -> ast.ClassDef:
        for node in self.tree.body:
            if isinstance(node, ast.ClassDef) and node.name == name:
                return node
        self.fail(f'Could not find class {name!r} in locustfile.py')

    def _dotted_name(self, node: ast.AST) -> Optional[str]:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            left = self._dotted_name(node.value)
            if left:
                return f'{left}.{node.attr}'
        return None

    def _task_weight(self, fn: ast.FunctionDef) -> Optional[int]:
        for deco in fn.decorator_list:
            if isinstance(deco, ast.Call) and self._dotted_name(deco.func) == 'task' and deco.args:
                first_arg = deco.args[0]
                if isinstance(first_arg, ast.Constant) and isinstance(first_arg.value, int):
                    return first_arg.value
        return None

    def test_locustfile_is_valid_python(self):
        self.assertIsInstance(self.tree, ast.Module)

    def test_wait_time_uses_between_1_and_3(self):
        class_node = self._get_class('ShopUser')
        wait_time_assign = None
        for node in class_node.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == 'wait_time':
                        wait_time_assign = node
                        break
        self.assertIsNotNone(wait_time_assign, 'ShopUser must define wait_time')
        self.assertIsInstance(wait_time_assign.value, ast.Call)
        self.assertEqual(self._dotted_name(wait_time_assign.value.func), 'between')
        self.assertEqual(len(wait_time_assign.value.args), 2)
        self.assertEqual(getattr(wait_time_assign.value.args[0], 'value', None), 1)
        self.assertEqual(getattr(wait_time_assign.value.args[1], 'value', None), 3)

    def test_has_exactly_two_task_methods(self):
        class_node = self._get_class('ShopUser')
        task_methods = []
        for node in class_node.body:
            if isinstance(node, ast.FunctionDef) and self._task_weight(node) is not None:
                task_methods.append(node.name)
        self.assertCountEqual(task_methods, ['products_list', 'create_order'])
