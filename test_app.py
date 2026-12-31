
import unittest
from unittest.mock import patch

from app import app


class SystemMonitorTests(unittest.TestCase):

    def setUp(self):
        app.testing = True
        self.client = app.test_client()

    # Test 1: Dashboard should load successfully
    def test_dashboard(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.content_type)

    # Test 2: Snapshot API should return JSON
    @patch("app.snapshot")
    def test_snapshot_api(self, mock_snapshot):
        mock_snapshot.return_value = {
            "cpu": 25,
            "memory": 60
        }

        response = self.client.get("/api/snapshot")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["cpu"], 25)
        self.assertEqual(response.json["memory"], 60)

    # Test 3: Processes API should return top 10 processes
    @patch("app.get_top_processes")
    def test_processes_api(self, mock_processes):
        mock_processes.return_value = [
            {
                "name": "python",
                "pid": 1234,
                "mem_mb": 50.0
            }
        ]

        response = self.client.get("/api/processes")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json[0]["name"], "python")
        mock_processes.assert_called_once_with(10)


if __name__ == "__main__":
    unittest.main()
