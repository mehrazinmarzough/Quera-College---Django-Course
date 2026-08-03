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
    Grades the student's integration tests located in `orders/tests.py`.

    This grader applies intentionally buggy "mutants" to the source code and checks
    that the student's tests fail (i.e., they "kill" each mutant).
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project_root = Path(__file__).resolve().parents[1]
        cls.manage_py = cls.project_root / "manage.py"
        cls.orders_dir = cls.project_root / "orders"

        cls.target_files = [
            cls.orders_dir / "views.py",
        ]

        cls._original_source = {p: p.read_text(encoding="utf-8") for p in cls.target_files}

    @classmethod
    def tearDownClass(cls):
        for p, content in cls._original_source.items():
            p.write_text(content, encoding="utf-8")
        super().tearDownClass()

    def _run_student_tests(self, extra_args: Iterable[str] = ()) -> Tuple[int, str]:
        """Run ONLY the student's tests (orders.tests) and return (rc, output)."""
        cmd = [
            sys.executable,
            str(self.manage_py),
            "test",
            "orders.tests",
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
        """Mutants are intentionally buggy implementations that the student's tests should catch."""
        return [
            # ================== gateway call ==================
        Mutant(
            name="checkout_calls_gateway_twice_on_failure",
            files={
                self.orders_dir / "views.py": """from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Order
from .services import charge_payment


class CheckoutAPIView(APIView):
    def post(self, request):
        item_name = request.data.get("item_name", "").strip()
        quantity = request.data.get("quantity")
        unit_price = request.data.get("unit_price")
        card_token = request.data.get("card_token", "")

        if not item_name or not quantity or not unit_price or not card_token:
            return Response({"detail": "invalid payload"}, status=status.HTTP_400_BAD_REQUEST)

        total_price = int(quantity) * int(unit_price)
        order = Order.objects.create(
            item_name=item_name,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            status="pending",
        )

        try:
            result = charge_payment(total_price, card_token)
        except Exception:
            # BUG: tries calling the gateway again even after failure
            try:
                charge_payment(total_price, card_token)
            except Exception:
                pass

            order.status = "failed"
            order.save(update_fields=["status"])
            return Response({"status": "failed"}, status=status.HTTP_502_BAD_GATEWAY)

        order.status = "paid"
        order.payment_ref = result.get("ref_id", "")
        order.save(update_fields=["status", "payment_ref"])

        return Response(
            {"status": "paid", "order_id": order.id, "payment_ref": order.payment_ref},
            status=status.HTTP_200_OK,
        )
""",
            },
        ),
            Mutant(
                name="checkout_calls_gateway_twice_on_success",
                files={
                    self.orders_dir / "views.py": """from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Order
from .services import charge_payment


class CheckoutAPIView(APIView):
    def post(self, request):
        item_name = request.data.get("item_name", "").strip()
        quantity = request.data.get("quantity")
        unit_price = request.data.get("unit_price")
        card_token = request.data.get("card_token", "")

        if not item_name or not quantity or not unit_price or not card_token:
            return Response({"detail": "invalid payload"}, status=status.HTTP_400_BAD_REQUEST)

        total_price = int(quantity) * int(unit_price)
        order = Order.objects.create(
            item_name=item_name,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            status="pending",
        )

        try:
            # BUG: charges the payment gateway twice
            charge_payment(total_price, card_token)
            result = charge_payment(total_price, card_token)
        except Exception:
            order.status = "failed"
            order.save(update_fields=["status"])
            return Response({"status": "failed"}, status=status.HTTP_502_BAD_GATEWAY)

        order.status = "paid"
        order.payment_ref = result.get("ref_id", "")
        order.save(update_fields=["status", "payment_ref"])

        return Response(
            {
                "status": "paid",
                "order_id": order.id,
                "payment_ref": order.payment_ref,
            },
            status=status.HTTP_200_OK,
        )
""",
                },
            ),

            # ================== success flow ==================

            Mutant(
                name="checkout_success_returns_wrong_http_status_in_response",
                files={
                    self.orders_dir / "views.py": """from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Order
from .services import charge_payment


class CheckoutAPIView(APIView):
    def post(self, request):
        item_name = request.data.get("item_name", "").strip()
        quantity = request.data.get("quantity")
        unit_price = request.data.get("unit_price")
        card_token = request.data.get("card_token", "")

        if not item_name or not quantity or not unit_price or not card_token:
            return Response({"detail": "invalid payload"}, status=status.HTTP_400_BAD_REQUEST)

        total_price = int(quantity) * int(unit_price)
        order = Order.objects.create(
            item_name=item_name,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            status="pending",
        )

        try:
            result = charge_payment(total_price, card_token)
        except Exception:
            order.status = "failed"
            order.save(update_fields=["status"])
            return Response({"status": "failed"}, status=status.HTTP_502_BAD_GATEWAY)

        order.status = "paid"
        order.payment_ref = result.get("ref_id", "")
        order.save(update_fields=["status", "payment_ref"])

        # BUG: returns 201 instead of 200
        return Response(
            {
                "status": "paid",
                "order_id": order.id,
                "payment_ref": order.payment_ref,
            },
            status=status.HTTP_201_CREATED,
        )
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

    def test_student_integration_tests_pass(self):
        rc, out = self._run_student_tests()
        if rc != 0:
            self.fail(
                "Student tests failed on the correct implementation.\n\n"
                "--- student test output ---\n"
                f"{out}"
            )

    # ---- One test per mutant ----


    # ======== gateway ===========

    def test_kills_mutant_checkout_calls_gateway_once_on_failure(self):
        self._assert_kills(
            "checkout_calls_gateway_twice_on_failure",
            "Gateway must be called exactly once for a checkout request.",
        )

    def test_kills_mutant_checkout_calls_gateway_once_on_success(self):
        self._assert_kills(
            "checkout_calls_gateway_twice_on_success",
            "Gateway must be called exactly once for a checkout request.",
        )

    # =========== success ==============

    def test_kills_mutant_checkout_success_http_200(self):
        self._assert_kills(
            "checkout_success_returns_wrong_http_status_in_response",
            "When the gateway success, endpoint must return HTTP 200.",
        )