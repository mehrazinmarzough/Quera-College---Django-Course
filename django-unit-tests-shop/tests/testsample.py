from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

from django.test import SimpleTestCase


@dataclass(frozen=True)
class Mutant:
    """A buggy version of one or more source files."""
    name: str
    files: Dict[Path, str]  # {absolute_path: new_content}


class GradeStudentTests(SimpleTestCase):
    """
    Grades the student's tests located in `store/tests/`.

    This grader applies intentionally buggy "mutants" to the source code and checks
    that the student's tests fail (i.e., they "kill" each mutant).
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project_root = Path(__file__).resolve().parents[1]
        cls.manage_py = cls.project_root / "manage.py"
        cls.store_dir = cls.project_root / "store"

        cls.target_files = [
            cls.store_dir / "models.py",
            cls.store_dir / "services.py",
            cls.store_dir / "utils.py",
        ]

        cls._original_source = {p: p.read_text(encoding="utf-8") for p in cls.target_files}

    @classmethod
    def tearDownClass(cls):
        for p, content in cls._original_source.items():
            p.write_text(content, encoding="utf-8")
        super().tearDownClass()

    def _run_student_tests(self, extra_args: Iterable[str] = ()) -> Tuple[int, str]:
        """Run ONLY the student's tests (store.tests) and return (rc, output)."""
        cmd = [
            sys.executable,
            str(self.manage_py),
            "test",
            "store.tests",
            "--keepdb",
            "--noinput",
            "-v",
            "0",
            *list(extra_args),
        ]

        proc = subprocess.run(
            cmd,
            cwd=str(self.project_root),
            capture_output=True,
            text=True,
            env=os.environ.copy(),
        )
        output = (proc.stdout or "") + "\n" + (proc.stderr or "")
        return proc.returncode, output

    def _write_files(self, changes: Dict[Path, str]) -> None:
        for p, content in changes.items():
            p.write_text(content, encoding="utf-8")

    def _restore_originals(self) -> None:
        self._write_files(self._original_source)

    def _mutants(self) -> List[Mutant]:
        """
        Mutants are intentionally buggy implementations that the student's tests
        should catch based on the exercise requirements.
        """
        return [
            # ================== Product.final_price ==================

            # Validation part 1: must reject negative discounts (< 0)
            Mutant(
                name="product_allows_negative_discount",
                files={
                    self.store_dir / "models.py": """from django.db import models


class Product(models.Model):
    title = models.CharField(max_length=120)
    price = models.PositiveIntegerField()
    discount_percent = models.IntegerField(default=0)

    def final_price(self):
        # BUG: only validates upper bound; negative discounts are allowed
        if self.discount_percent > 100:
            raise ValueError("discount must be between 0 and 100")
        return self.price * (100 - self.discount_percent) // 100
""",
                },
            ),

            # Validation part 2: must reject discounts > 100
            Mutant(
                name="product_allows_discount_over_100",
                files={
                    self.store_dir / "models.py": """from django.db import models


class Product(models.Model):
    title = models.CharField(max_length=120)
    price = models.PositiveIntegerField()
    discount_percent = models.IntegerField(default=0)

    def final_price(self):
        # BUG: only validates lower bound; discounts > 100 are allowed
        if self.discount_percent < 0:
            raise ValueError("discount must be between 0 and 100")
        return self.price * (100 - self.discount_percent) // 100
""",
                },
            ),

            # Must return correct final price (not discount amount)
            Mutant(
                name="product_returns_false_final_price",
                files={
                    self.store_dir / "models.py": """from django.db import models


class Product(models.Model):
    title = models.CharField(max_length=120)
    price = models.PositiveIntegerField()
    discount_percent = models.IntegerField(default=0)

    def final_price(self):
        if self.discount_percent < 0 or self.discount_percent > 100:
            raise ValueError("discount must be between 0 and 100")
        # BUG: returns discount amount instead of final price
        return self.price * self.discount_percent // 100
""",
                },
            ),

            # ================== ShippingCalculator.calculate ==================

            Mutant(
                name="shipping_returns_false_amount",
                files={
                    self.store_dir / "services.py": """class ShippingCalculator:
    BASE = 10000
    PER_KM = 200

    def calculate(self, weight_kg: float, distance_km: float) -> int:
        if weight_kg <= 0:
            raise ValueError("weight must be positive")
        if distance_km <= 0:
            raise ValueError("distance must be positive")

        amount = self.BASE + int(distance_km * self.PER_KM) + int(weight_kg * 500)

        # BUG: adds an unexpected handling fee ONLY for non-long distances (<= 100)
        if distance_km <= 100:
            amount += 1000

        if distance_km > 100:
            amount += 5000

        return amount
""",
                },
            ),

            Mutant(
                name="shipping_does_not_validate_weight",
                files={
                    self.store_dir / "services.py": """class ShippingCalculator:
    BASE = 10000
    PER_KM = 200

    def calculate(self, weight_kg: float, distance_km: float) -> int:
        # BUG: missing weight validation only
        if distance_km <= 0:
            raise ValueError("distance must be positive")

        amount = self.BASE + int(distance_km * self.PER_KM) + int(weight_kg * 500)
        if distance_km > 100:
            amount += 5000
        return amount
""",
                },
            ),

        ]

    def _get_mutant(self, name: str) -> Mutant:
        for m in self._mutants():
            if m.name == name:
                return m
        raise AssertionError(f"Internal error: mutant not found: {name}")

    def _assert_kills(self, mutant_name: str, hint: str) -> None:
        """
        Apply a mutant and assert the student's tests FAIL.
        If the student's tests still PASS, we fail with a clear hint.
        """
        mutant = self._get_mutant(mutant_name)
        try:
            self._write_files(mutant.files)
            rc, _out = self._run_student_tests()
            if rc == 0:
                self.fail(
                    "Your tests did NOT catch this bug:\n"
                    f"- Mutant: {mutant.name}\n"
                    f"- What this mutant breaks: {hint}\n\n"
                    "Fix: add/strengthen tests to cover this behavior.\n"
                )
        finally:
            self._restore_originals()

    def test_student_unit_tests_pass(self):
        rc, out = self._run_student_tests()
        if rc != 0:
            self.fail(
                "Student tests failed on the correct implementation.\n\n"
                "--- student test output ---\n"
                f"{out}"
            )

    # ---- One test per mutant ----

    # Product.final_price
    def test_kills_mutant_product_rejects_negative_discount(self):
        self._assert_kills(
            "product_allows_negative_discount",
            "final_price() must raise ValueError when discount_percent < 0.",
        )

    def test_kills_mutant_product_rejects_discount_over_100(self):
        self._assert_kills(
            "product_allows_discount_over_100",
            "final_price() must raise ValueError when discount_percent > 100.",
        )

    def test_kills_mutant_product_returns_correct_final_price(self):
        self._assert_kills(
            "product_returns_false_final_price",
            "final_price() must return the correct final price.",
        )


    # ShippingCalculator.calculate
    def test_kills_mutant_shipping_return_correct_amount(self):
        self._assert_kills(
            "shipping_returns_false_amount",
            "calculate() must return the correct amount.",
        )

    def test_kills_mutant_shipping_raises_for_invalid_weight(self):
        self._assert_kills(
            "shipping_does_not_validate_weight",
            "calculate() must raise ValueError for non-positive weight_kg.",
        )