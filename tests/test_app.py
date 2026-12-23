import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def empty_activity(monkeypatch):
    activity_name = "Test Activity"
    activity = {"participants": []}
    monkeypatch.setitem(activities, activity_name, activity)
    return activity_name, activity


def test_get_activities_returns_activity_details(client):
    # Arrange
    activity_name = "Chess Club"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    response_activities = response.json()
    assert activity_name in response_activities
    assert response_activities[activity_name]["participants"]


def test_signup_adds_participant(client, empty_activity):
    # Arrange
    activity_name, activity = empty_activity
    email = "student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"
    assert activity["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"
    email = "student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_rejects_duplicate_participant(client, empty_activity):
    # Arrange
    activity_name, activity = empty_activity
    email = "student@mergington.edu"
    activity["participants"].append(email)

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activity["participants"] == [email]


def test_unregister_removes_participant(client, empty_activity):
    # Arrange
    activity_name, activity = empty_activity
    participant = "student@mergington.edu"
    activity["participants"].append(participant)

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": participant},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Unregistered {participant} from {activity_name}"
    assert activity["participants"] == []


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Activity"
    participant = "student@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": participant},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_rejects_unregistered_participant(client, empty_activity):
    # Arrange
    activity_name, _ = empty_activity
    participant = "student@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": participant},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
