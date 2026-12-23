import unittest

from fastapi.testclient import TestClient
from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.activity_name = "Test Activity"
        self.original_activity = activities.get(self.activity_name)

    def tearDown(self):
        self.client.close()
        if self.original_activity is None:
            activities.pop(self.activity_name, None)
        else:
            activities[self.activity_name] = self.original_activity

    def test_unregister_removes_participant(self):
        participant = "student@mergington.edu"
        activities[self.activity_name] = {"participants": [participant]}

        response = self.client.delete(
            f"/activities/{self.activity_name}/signup",
            params={"email": participant},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["message"],
            f"Unregistered {participant} from {self.activity_name}",
        )
        self.assertEqual(activities[self.activity_name]["participants"], [])

    def test_unregister_rejects_unknown_activity(self):
        response = self.client.delete(
            "/activities/Unknown%20Activity/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unregister_rejects_unregistered_participant(self):
        activities[self.activity_name] = {"participants": []}

        response = self.client.delete(
            f"/activities/{self.activity_name}/signup",
            params={"email": "student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"],
            "Student is not signed up for this activity",
        )
