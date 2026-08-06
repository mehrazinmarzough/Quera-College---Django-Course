import asyncio
import unittest

from fetcher import fetch_one, fetch_all, run_fetcher


class TestSample(unittest.TestCase):
    def test_basic_fetch_one(self):
        resource = {"name": "users", "delay": 0.01}
        result = asyncio.run(fetch_one(resource))
        self.assertEqual(result["name"], "users")
        self.assertEqual(result["status"], "done")
        self.assertNotIn("status", resource)

    def test_basic_fetch_all(self):
        resources = [
            {"name": "users", "delay": 0.01},
            {"name": "posts", "delay": 0.01},
        ]
        result = asyncio.run(fetch_all(resources))
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["name"], "users")
        self.assertEqual(result[1]["status"], "done")

    def test_basic_run_fetcher(self):
        resources = [{"name": "users", "delay": 0.01}]
        result = run_fetcher(resources)
        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["status"], "done")


if __name__ == "__main__":
    unittest.main()
