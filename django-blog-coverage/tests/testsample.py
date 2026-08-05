import re
import subprocess
from contextlib import contextmanager
from pathlib import Path

from django.test import TestCase


def run_command(command: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(command, shell=True, cwd=str(cwd), capture_output=True, text=True)


@contextmanager
def installed_student_tests(project_root: Path):
    blog_dir = project_root / "blog"
    student_file = project_root / "coverage_tests.py"
    active_tests_file = blog_dir / "tests.py"
    original = active_tests_file.read_text(encoding="utf-8") if active_tests_file.exists() else None

    if not student_file.exists():
        raise AssertionError("Student file coverage_tests.py was not found.")

    active_tests_file.write_text(student_file.read_text(encoding="utf-8"), encoding="utf-8")
    try:
        yield
    finally:
        if original is None:
            if active_tests_file.exists():
                active_tests_file.unlink()
        else:
            active_tests_file.write_text(original, encoding="utf-8")


class CoverageGrader(TestCase):
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    OMIT_PATTERN = "blog/tests.py,blog/migrations/*"

    def assert_tests_were_discovered(self, output: str) -> None:
        match = re.search(r"Ran (\d+) test", output)
        if not match:
            self.fail(f"Django did not report any executed tests. Output:\n{output}")
        if int(match.group(1)) == 0:
            self.fail("No tests were discovered. Please add at least one real test case.")

    def run_student_suite(self) -> subprocess.CompletedProcess:
        command = (
            "coverage run --branch --source=blog "
            f"--omit='{self.OMIT_PATTERN}' "
            "manage.py test blog --failfast --noinput"
        )
        return run_command(command, self.PROJECT_ROOT)

    def assert_correct_code_passes(self) -> None:
        result = self.run_student_suite()
        output = result.stdout + result.stderr
        self.assert_tests_were_discovered(output)
        if result.returncode != 0:
            self.fail(
                "Your tests failed on the correct implementation. Please fix your assertions.\n\n"
                f"--- Output ---\n{output}"
            )

    def assert_coverage_is_high_enough(self) -> None:
        report = run_command(
            f"coverage report --omit='{self.OMIT_PATTERN}' --fail-under=90",
            self.PROJECT_ROOT,
        )
        if report.returncode != 0:
            self.fail(
                "The coverage threshold was not reached. Please add more meaningful tests until blog coverage is at least 90%.\n\n"
                f"--- Coverage report ---\n{report.stdout}{report.stderr}"
            )

    def test_student_tests_pass_and_reach_coverage_threshold(self):
        with installed_student_tests(self.PROJECT_ROOT):
            self.assert_correct_code_passes()
            self.assert_coverage_is_high_enough()
