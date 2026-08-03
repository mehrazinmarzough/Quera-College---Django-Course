from django.test import TestCase
from .utils import normalize_username


class UtilsUnitTests(TestCase):
    def test_remove_first_and_last_spaces(self):
        u1 = normalize_username(" test_username")
        u2 = normalize_username("test_username ")
        u3 = normalize_username(" test_username ")
        u4 = normalize_username("test_username")
        u5 = normalize_username("   test_username  ")
        self.assertEqual(u1, "test_username")
        self.assertEqual(u2, "test_username")
        self.assertEqual(u3, "test_username")
        self.assertEqual(u4, "test_username")
        self.assertEqual(u5, "test_username")

    def test_remove_spaces_between(self):
        u1 = normalize_username("test username")
        u2 = normalize_username("test   username")
        self.assertEqual(u1, "test username")
        self.assertEqual(u2, "test username")

    def test_capital_letters(self):
        u1 = normalize_username("Testusername")
        u2 = normalize_username("TestUsername")
        u3 = normalize_username("TESTUSERNAME")
        self.assertEqual(u1, "testusername")
        self.assertEqual(u2, "testusername")
        self.assertEqual(u3, "testusername")

    def test_none_empty_input(self):
        with self.assertRaisesMessage(ValueError, "username is required"):
            normalize_username(None)

        with self.assertRaisesMessage(ValueError, "username is required"):
            normalize_username("")

        with self.assertRaisesMessage(ValueError, "username is required"):
            normalize_username(" ")

        with self.assertRaisesMessage(ValueError, "username is required"):
            normalize_username("   ")







