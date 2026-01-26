from fastapi.testclient import TestClient
from main import app
from database import get_db, Base, engine
from models import User
from auth import create_access_token
import pytest

# Override dependency if needed (not strictly needed for TestClient usually)

client = TestClient(app)

def test_get_registrations_public_access():
    print("\nTesting public access to /api/sports/registrations")
    # Try accessing without token
    response = client.get("/api/sports/registrations")
    print(f"Status Code (No Token): {response.status_code}")
    print(f"Response: {response.json()}")

    assert response.status_code != 401, "Endpoint should NOT be 401"

def test_get_registrations_with_token():
    # Create a dummy token
    print("\nTesting access with token")
    token = create_access_token(data={"sub": "admin", "role": "admin"})
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.get("/api/sports/registrations?page=1&page_size=10", headers=headers)
    print(f"Status Code (With Token): {response.status_code}")
    
    if response.status_code != 200:
        print(f"Error: {response.text}")

if __name__ == "__main__":
    try:
        test_get_registrations_public_access()
        test_get_registrations_with_token()
        print("Tests finished.")
    except AssertionError as e:
        print(f"FAIL: {e}")
    except Exception as e:
        print(f"ERROR: {e}")
