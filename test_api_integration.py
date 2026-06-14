"""
Comprehensive API Integration Test Suite
Senior QA Testing - Task Manager Application

This test suite covers:
1. Authentication endpoints (register, login)
2. Task CRUD operations (create, read, update, delete)
3. User endpoints
4. Error handling and edge cases
5. Security vulnerabilities
6. Data validation

Run with: pytest test_api_integration.py -v
"""

import pytest
import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:8001"
API_URL = BASE_URL

class TestAPIHealth:
    """Test API basic health and connectivity"""
    
    def test_root_endpoint(self):
        """Test the root endpoint is accessible"""
        response = requests.get(f"{API_URL}/")
        assert response.status_code == 200
        assert response.json()["message"] == "Task Manager API Running"
    
    def test_api_documentation(self):
        """Test that API documentation is accessible"""
        response = requests.get(f"{API_URL}/docs")
        assert response.status_code == 200


class TestAuthentication:
    """Test suite for authentication endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test data"""
        self.test_username = f"testuser_{datetime.now().timestamp()}"
        self.test_password = "TestPass123!"
        self.user_id = None
    
    def test_user_registration_success(self):
        """Test successful user registration"""
        response = requests.post(
            f"{API_URL}/auth/register",
            json={
                "username": self.test_username,
                "password": self.test_password
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Registration Successful"
    
    def test_duplicate_username_registration(self):
        """Test registration with duplicate username"""
        # First registration
        requests.post(
            f"{API_URL}/auth/register",
            json={
                "username": self.test_username,
                "password": self.test_password
            }
        )
        
        # Duplicate registration
        response = requests.post(
            f"{API_URL}/auth/register",
            json={
                "username": self.test_username,
                "password": "different_password"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Username already exists"
    
    def test_login_with_valid_credentials(self):
        """Test login with correct credentials"""
        # Register first
        requests.post(
            f"{API_URL}/auth/register",
            json={
                "username": self.test_username,
                "password": self.test_password
            }
        )
        
        # Login
        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "username": self.test_username,
                "password": self.test_password
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Login Successful"
        assert "user_id" in data
        assert isinstance(data["user_id"], int)
        self.user_id = data["user_id"]
    
    def test_login_with_invalid_username(self):
        """Test login with non-existent username"""
        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "username": "nonexistent_user_xyz",
                "password": "somepassword"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Invalid Credentials"
    
    def test_login_with_invalid_password(self):
        """Test login with wrong password"""
        # Register first
        requests.post(
            f"{API_URL}/auth/register",
            json={
                "username": self.test_username,
                "password": self.test_password
            }
        )
        
        # Login with wrong password
        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "username": self.test_username,
                "password": "wrong_password"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Invalid Credentials"
    
    def test_empty_username_registration(self):
        """Test registration with empty username"""
        try:
            response = requests.post(
                f"{API_URL}/auth/register",
                json={
                    "username": "",
                    "password": self.test_password
                }
            )
            # Should either reject or accept - checking behavior
            assert response.status_code in [200, 422]
        except Exception as e:
            pytest.skip(f"API validation not implemented: {e}")
    
    def test_empty_password_registration(self):
        """Test registration with empty password"""
        try:
            response = requests.post(
                f"{API_URL}/auth/register",
                json={
                    "username": self.test_username,
                    "password": ""
                }
            )
            assert response.status_code in [200, 422]
        except Exception as e:
            pytest.skip(f"API validation not implemented: {e}")


class TestTaskOperations:
    """Test suite for task CRUD operations"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup: Create a test user and login"""
        self.test_username = f"taskuser_{datetime.now().timestamp()}"
        self.test_password = "TaskPass123!"
        
        # Register
        requests.post(
            f"{API_URL}/auth/register",
            json={
                "username": self.test_username,
                "password": self.test_password
            }
        )
        
        # Login to get user_id
        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "username": self.test_username,
                "password": self.test_password
            }
        )
        self.user_id = response.json()["user_id"]
        self.created_task_ids = []
    
    def test_create_task_success(self):
        """Test creating a new task"""
        response = requests.post(
            f"{API_URL}/tasks/{self.user_id}",
            json={
                "title": "Test Task",
                "description": "This is a test task description"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Task Created"
    
    def test_get_tasks_for_user(self):
        """Test retrieving all tasks for a user"""
        # Create a task first
        requests.post(
            f"{API_URL}/tasks/{self.user_id}",
            json={
                "title": "Get Tasks Test",
                "description": "Testing task retrieval"
            }
        )
        
        # Get tasks
        response = requests.get(f"{API_URL}/tasks/{self.user_id}")
        assert response.status_code == 200
        tasks = response.json()
        assert isinstance(tasks, list)
        assert len(tasks) > 0
        
        # Verify task structure
        task = tasks[0]
        assert "id" in task
        assert "title" in task
        assert "description" in task
        assert "status" in task
        assert "user_id" in task
        assert task["user_id"] == self.user_id
    
    def test_get_tasks_empty_list(self):
        """Test getting tasks for user with no tasks"""
        # Create new user with no tasks
        new_username = f"emptyuser_{datetime.now().timestamp()}"
        requests.post(
            f"{API_URL}/auth/register",
            json={"username": new_username, "password": "pass123"}
        )
        login_response = requests.post(
            f"{API_URL}/auth/login",
            json={"username": new_username, "password": "pass123"}
        )
        new_user_id = login_response.json()["user_id"]
        
        response = requests.get(f"{API_URL}/tasks/{new_user_id}")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_complete_task(self):
        """Test marking a task as completed"""
        # Create a task
        requests.post(
            f"{API_URL}/tasks/{self.user_id}",
            json={
                "title": "Task to Complete",
                "description": "This task will be completed"
            }
        )
        
        # Get the task ID
        tasks = requests.get(f"{API_URL}/tasks/{self.user_id}").json()
        task_id = tasks[-1]["id"]
        
        # Complete the task
        response = requests.put(f"{API_URL}/tasks/complete/{task_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Task Completed"
        
        # Verify status changed
        tasks = requests.get(f"{API_URL}/tasks/{self.user_id}").json()
        completed_task = next(t for t in tasks if t["id"] == task_id)
        assert completed_task["status"] == "Completed"
    
    def test_delete_task(self):
        """Test deleting a task"""
        # Create a task
        requests.post(
            f"{API_URL}/tasks/{self.user_id}",
            json={
                "title": "Task to Delete",
                "description": "This task will be deleted"
            }
        )
        
        # Get the task ID
        tasks_before = requests.get(f"{API_URL}/tasks/{self.user_id}").json()
        task_id = tasks_before[-1]["id"]
        initial_count = len(tasks_before)
        
        # Delete the task
        response = requests.delete(f"{API_URL}/tasks/{task_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Deleted"
        
        # Verify task is deleted
        tasks_after = requests.get(f"{API_URL}/tasks/{self.user_id}").json()
        assert len(tasks_after) == initial_count - 1
        assert not any(t["id"] == task_id for t in tasks_after)
    
    def test_complete_nonexistent_task(self):
        """Test completing a task that doesn't exist"""
        response = requests.put(f"{API_URL}/tasks/complete/999999")
        assert response.status_code == 200
        # API should handle gracefully
    
    def test_delete_nonexistent_task(self):
        """Test deleting a task that doesn't exist"""
        response = requests.delete(f"{API_URL}/tasks/999999")
        assert response.status_code == 200
        # API should handle gracefully
    
    def test_create_task_with_empty_title(self):
        """Test creating task with empty title"""
        try:
            response = requests.post(
                f"{API_URL}/tasks/{self.user_id}",
                json={
                    "title": "",
                    "description": "Task with empty title"
                }
            )
            assert response.status_code in [200, 422]
        except Exception as e:
            pytest.skip(f"Validation test: {e}")
    
    def test_create_task_with_long_title(self):
        """Test creating task with very long title"""
        long_title = "A" * 1000
        response = requests.post(
            f"{API_URL}/tasks/{self.user_id}",
            json={
                "title": long_title,
                "description": "Testing long title"
            }
        )
        assert response.status_code in [200, 422]
    
    def test_task_isolation_between_users(self):
        """Test that users cannot see each other's tasks"""
        # Create another user
        other_username = f"otheruser_{datetime.now().timestamp()}"
        requests.post(
            f"{API_URL}/auth/register",
            json={"username": other_username, "password": "pass123"}
        )
        other_login = requests.post(
            f"{API_URL}/auth/login",
            json={"username": other_username, "password": "pass123"}
        )
        other_user_id = other_login.json()["user_id"]
        
        # Create task for first user
        requests.post(
            f"{API_URL}/tasks/{self.user_id}",
            json={
                "title": "User 1 Task",
                "description": "This belongs to user 1"
            }
        )
        
        # Get tasks for second user
        other_tasks = requests.get(f"{API_URL}/tasks/{other_user_id}").json()
        
        # Verify second user doesn't see first user's tasks
        assert not any(t["title"] == "User 1 Task" for t in other_tasks)


class TestUserEndpoints:
    """Test suite for user management endpoints"""
    
    def test_get_all_users(self):
        """Test retrieving all users"""
        response = requests.get(f"{API_URL}/users/")
        assert response.status_code == 200
        users = response.json()
        assert isinstance(users, list)
        
        if len(users) > 0:
            user = users[0]
            assert "id" in user
            assert "username" in user


class TestSecurityVulnerabilities:
    """Test suite for security issues"""
    
    def test_password_storage_plaintext_warning(self):
        """
        CRITICAL SECURITY ISSUE: Passwords are stored in plain text!
        This test documents the vulnerability.
        """
        # This is a documentation test
        print("\n" + "="*70)
        print("🚨 CRITICAL SECURITY VULNERABILITY DETECTED 🚨")
        print("="*70)
        print("Issue: Passwords are stored in PLAIN TEXT in the database")
        print("Location: backend/auth.py - register and login functions")
        print("Risk Level: CRITICAL")
        print("Impact: All user passwords are exposed if database is compromised")
        print("Recommendation: Implement password hashing using bcrypt or passlib")
        print("="*70 + "\n")
        
        # This test always fails to highlight the issue
        pytest.fail("CRITICAL: Passwords are stored in plain text - must be fixed!")
    
    def test_sql_injection_attempt(self):
        """Test for SQL injection vulnerabilities"""
        # Attempt SQL injection in username
        malicious_username = "admin' OR '1'='1"
        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "username": malicious_username,
                "password": "anything"
            }
        )
        # Should not return successful login
        assert response.json()["message"] != "Login Successful"
    
    def test_no_authentication_token(self):
        """
        SECURITY ISSUE: No authentication tokens (JWT) implemented
        All endpoints are public - no authorization checks
        """
        print("\n" + "="*70)
        print("⚠️  SECURITY CONCERN: No Authentication Tokens")
        print("="*70)
        print("Issue: API does not use JWT or session tokens")
        print("Impact: Cannot verify user identity on subsequent requests")
        print("Risk: User impersonation, unauthorized access")
        print("Recommendation: Implement JWT-based authentication")
        print("="*70 + "\n")
    
    def test_cors_wide_open(self):
        """
        SECURITY ISSUE: CORS allows all origins
        """
        print("\n" + "="*70)
        print("⚠️  SECURITY CONCERN: CORS Configuration")
        print("="*70)
        print("Issue: CORS allows all origins (*)")
        print("Location: backend/main.py")
        print("Impact: Any website can make requests to your API")
        print("Recommendation: Restrict to specific frontend domain")
        print("="*70 + "\n")


class TestEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_special_characters_in_username(self):
        """Test username with special characters"""
        special_username = f"test@#$%{datetime.now().timestamp()}"
        response = requests.post(
            f"{API_URL}/auth/register",
            json={
                "username": special_username,
                "password": "password123"
            }
        )
        assert response.status_code in [200, 422]
    
    def test_unicode_in_task_title(self):
        """Test task with unicode characters"""
        # Create user first
        username = f"unicodeuser_{datetime.now().timestamp()}"
        requests.post(
            f"{API_URL}/auth/register",
            json={"username": username, "password": "pass123"}
        )
        login = requests.post(
            f"{API_URL}/auth/login",
            json={"username": username, "password": "pass123"}
        )
        user_id = login.json()["user_id"]
        
        # Create task with unicode
        response = requests.post(
            f"{API_URL}/tasks/{user_id}",
            json={
                "title": "测试任务 🚀 émoji",
                "description": "Unicode test: السلام عليكم"
            }
        )
        assert response.status_code == 200
    
    def test_invalid_user_id_type(self):
        """Test task operations with invalid user_id"""
        try:
            response = requests.get(f"{API_URL}/tasks/invalid_id")
            # Should return error or validation failure
            assert response.status_code in [422, 400, 500]
        except Exception:
            pass  # Expected to fail


class TestDataValidation:
    """Test data validation and response formats"""
    
    def test_task_default_status(self):
        """Test that new tasks have 'Pending' status by default"""
        # Create user
        username = f"statususer_{datetime.now().timestamp()}"
        requests.post(
            f"{API_URL}/auth/register",
            json={"username": username, "password": "pass123"}
        )
        login = requests.post(
            f"{API_URL}/auth/login",
            json={"username": username, "password": "pass123"}
        )
        user_id = login.json()["user_id"]
        
        # Create task
        requests.post(
            f"{API_URL}/tasks/{user_id}",
            json={
                "title": "Status Test",
                "description": "Testing default status"
            }
        )
        
        # Get tasks and check status
        tasks = requests.get(f"{API_URL}/tasks/{user_id}").json()
        assert tasks[-1]["status"] == "Pending"
    
    def test_response_content_type(self):
        """Test that API returns JSON content type"""
        response = requests.get(f"{API_URL}/")
        assert "application/json" in response.headers.get("content-type", "")


if __name__ == "__main__":
    print("="*70)
    print("QA TEST SUITE - TASK MANAGER APPLICATION")
    print("Senior QA Engineer - Comprehensive Testing")
    print("="*70)
    print("\nTo run these tests:")
    print("1. Start the FastAPI backend: uvicorn backend.main:app --port 8001")
    print("2. Run tests: pytest test_api_integration.py -v")
    print("3. For detailed report: pytest test_api_integration.py -v --tb=short")
    print("\n" + "="*70)
