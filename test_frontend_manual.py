"""
Frontend Testing Guide and Automated Checks
Senior QA Testing - Task Manager Frontend (Streamlit)

This script provides:
1. Automated API connectivity tests from frontend perspective
2. Manual testing checklist
3. UI/UX validation points
4. Accessibility concerns
"""

import requests
import time
from datetime import datetime

API_URL = "http://127.0.0.1:8001"

class FrontendTestHelper:
    """Helper class to test frontend-backend integration"""
    
    def __init__(self):
        self.api_url = API_URL
        self.test_results = []
    
    def log_test(self, test_name, status, message=""):
        """Log test results"""
        result = {
            "test": test_name,
            "status": status,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{icon} {test_name}: {status} {message}")
    
    def test_api_connectivity(self):
        """Test that frontend can reach backend"""
        print("\n" + "="*70)
        print("FRONTEND API CONNECTIVITY TESTS")
        print("="*70 + "\n")
        
        try:
            response = requests.get(f"{self.api_url}/", timeout=5)
            if response.status_code == 200:
                self.log_test("API Connection", "PASS", "Backend is reachable")
            else:
                self.log_test("API Connection", "FAIL", f"Status: {response.status_code}")
        except requests.exceptions.ConnectionError:
            self.log_test("API Connection", "FAIL", "Cannot connect to backend")
            print("\n⚠️  Backend server is not running!")
            print("Start it with: uvicorn backend.main:app --port 8001")
            return False
        except Exception as e:
            self.log_test("API Connection", "FAIL", str(e))
            return False
        
        return True
    
    def test_registration_flow(self):
        """Test the registration user flow"""
        print("\n" + "="*70)
        print("TESTING REGISTRATION FLOW")
        print("="*70 + "\n")
        
        test_user = f"frontend_test_{int(time.time())}"
        test_pass = "TestPass123"
        
        try:
            # Test registration
            response = requests.post(
                f"{self.api_url}/auth/register",
                json={"username": test_user, "password": test_pass}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("message") == "Registration Successful":
                    self.log_test("Registration Success", "PASS")
                else:
                    self.log_test("Registration Success", "WARN", f"Unexpected message: {data.get('message')}")
            else:
                self.log_test("Registration Success", "FAIL", f"Status: {response.status_code}")
            
            # Test duplicate registration
            response2 = requests.post(
                f"{self.api_url}/auth/register",
                json={"username": test_user, "password": test_pass}
            )
            data2 = response2.json()
            
            if data2.get("message") == "Username already exists":
                self.log_test("Duplicate Username Handling", "PASS")
            else:
                self.log_test("Duplicate Username Handling", "FAIL", "Should reject duplicate")
            
        except Exception as e:
            self.log_test("Registration Flow", "FAIL", str(e))
    
    def test_login_flow(self):
        """Test the login user flow"""
        print("\n" + "="*70)
        print("TESTING LOGIN FLOW")
        print("="*70 + "\n")
        
        test_user = f"login_test_{int(time.time())}"
        test_pass = "LoginPass123"
        
        try:
            # Register user first
            requests.post(
                f"{self.api_url}/auth/register",
                json={"username": test_user, "password": test_pass}
            )
            
            # Test valid login
            response = requests.post(
                f"{self.api_url}/auth/login",
                json={"username": test_user, "password": test_pass}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("message") == "Login Successful" and "user_id" in data:
                    self.log_test("Valid Login", "PASS", f"User ID: {data['user_id']}")
                    return data["user_id"]
                else:
                    self.log_test("Valid Login", "FAIL", "Missing user_id in response")
            else:
                self.log_test("Valid Login", "FAIL", f"Status: {response.status_code}")
            
            # Test invalid login
            response2 = requests.post(
                f"{self.api_url}/auth/login",
                json={"username": test_user, "password": "WrongPassword"}
            )
            data2 = response2.json()
            
            if data2.get("message") == "Invalid Credentials":
                self.log_test("Invalid Login Rejection", "PASS")
            else:
                self.log_test("Invalid Login Rejection", "FAIL", "Should reject wrong password")
                
        except Exception as e:
            self.log_test("Login Flow", "FAIL", str(e))
            return None
    
    def test_task_operations_flow(self):
        """Test complete task management flow"""
        print("\n" + "="*70)
        print("TESTING TASK MANAGEMENT FLOW")
        print("="*70 + "\n")
        
        # Setup: Create user and login
        test_user = f"task_test_{int(time.time())}"
        requests.post(
            f"{self.api_url}/auth/register",
            json={"username": test_user, "password": "pass123"}
        )
        login_response = requests.post(
            f"{self.api_url}/auth/login",
            json={"username": test_user, "password": "pass123"}
        )
        user_id = login_response.json()["user_id"]
        
        try:
            # Test: Create task
            create_response = requests.post(
                f"{self.api_url}/tasks/{user_id}",
                json={
                    "title": "Frontend Test Task",
                    "description": "Testing task creation from frontend"
                }
            )
            
            if create_response.status_code == 200:
                self.log_test("Create Task", "PASS")
            else:
                self.log_test("Create Task", "FAIL", f"Status: {create_response.status_code}")
            
            # Test: Get tasks
            get_response = requests.get(f"{self.api_url}/tasks/{user_id}")
            
            if get_response.status_code == 200:
                tasks = get_response.json()
                if len(tasks) > 0:
                    self.log_test("Get Tasks", "PASS", f"Found {len(tasks)} task(s)")
                    task_id = tasks[-1]["id"]
                    
                    # Test: Complete task
                    complete_response = requests.put(
                        f"{self.api_url}/tasks/complete/{task_id}"
                    )
                    
                    if complete_response.status_code == 200:
                        # Verify status changed
                        verify_response = requests.get(f"{self.api_url}/tasks/{user_id}")
                        updated_tasks = verify_response.json()
                        completed_task = next(t for t in updated_tasks if t["id"] == task_id)
                        
                        if completed_task["status"] == "Completed":
                            self.log_test("Complete Task", "PASS")
                        else:
                            self.log_test("Complete Task", "FAIL", "Status not updated")
                    else:
                        self.log_test("Complete Task", "FAIL")
                    
                    # Test: Delete task
                    delete_response = requests.delete(f"{self.api_url}/tasks/{task_id}")
                    
                    if delete_response.status_code == 200:
                        # Verify deletion
                        verify_response = requests.get(f"{self.api_url}/tasks/{user_id}")
                        remaining_tasks = verify_response.json()
                        
                        if not any(t["id"] == task_id for t in remaining_tasks):
                            self.log_test("Delete Task", "PASS")
                        else:
                            self.log_test("Delete Task", "FAIL", "Task still exists")
                    else:
                        self.log_test("Delete Task", "FAIL")
                else:
                    self.log_test("Get Tasks", "FAIL", "No tasks returned")
            else:
                self.log_test("Get Tasks", "FAIL")
                
        except Exception as e:
            self.log_test("Task Operations Flow", "FAIL", str(e))
    
    def test_dashboard_metrics(self):
        """Test that dashboard can calculate metrics correctly"""
        print("\n" + "="*70)
        print("TESTING DASHBOARD METRICS")
        print("="*70 + "\n")
        
        # Setup: Create user with multiple tasks
        test_user = f"metrics_test_{int(time.time())}"
        requests.post(
            f"{self.api_url}/auth/register",
            json={"username": test_user, "password": "pass123"}
        )
        login_response = requests.post(
            f"{self.api_url}/auth/login",
            json={"username": test_user, "password": "pass123"}
        )
        user_id = login_response.json()["user_id"]
        
        try:
            # Create 3 pending tasks
            for i in range(3):
                requests.post(
                    f"{self.api_url}/tasks/{user_id}",
                    json={
                        "title": f"Pending Task {i+1}",
                        "description": f"Task {i+1}"
                    }
                )
            
            # Get tasks and mark one as completed
            tasks = requests.get(f"{self.api_url}/tasks/{user_id}").json()
            requests.put(f"{self.api_url}/tasks/complete/{tasks[0]['id']}")
            
            # Re-fetch tasks
            tasks = requests.get(f"{self.api_url}/tasks/{user_id}").json()
            
            # Calculate metrics (like frontend does)
            total_tasks = len(tasks)
            pending_tasks = len([t for t in tasks if t["status"] == "Pending"])
            completed_tasks = len([t for t in tasks if t["status"] == "Completed"])
            
            print(f"📊 Metrics: Total={total_tasks}, Pending={pending_tasks}, Completed={completed_tasks}")
            
            if total_tasks == 3 and pending_tasks == 2 and completed_tasks == 1:
                self.log_test("Dashboard Metrics Calculation", "PASS")
            else:
                self.log_test("Dashboard Metrics Calculation", "FAIL", 
                            f"Expected 3/2/1, got {total_tasks}/{pending_tasks}/{completed_tasks}")
                
        except Exception as e:
            self.log_test("Dashboard Metrics", "FAIL", str(e))
    
    def print_manual_test_checklist(self):
        """Print manual testing checklist for QA"""
        print("\n" + "="*70)
        print("MANUAL FRONTEND TESTING CHECKLIST")
        print("="*70 + "\n")
        
        checklist = [
            {
                "category": "🔐 Authentication UI",
                "tests": [
                    "Register page is accessible from sidebar menu",
                    "Login page is accessible from sidebar menu",
                    "Password field shows dots/asterisks (type='password')",
                    "Registration shows success message",
                    "Duplicate username shows error message",
                    "Invalid login shows error message",
                    "Successful login redirects to dashboard",
                    "Empty username/password shows appropriate validation"
                ]
            },
            {
                "category": "📊 Dashboard UI",
                "tests": [
                    "Welcome message shows correct username",
                    "Logout button is visible and works",
                    "Three metric cards display correctly (Total, Pending, Completed)",
                    "Metrics update in real-time after task actions",
                    "Dashboard reloads after logout",
                    "Session persists on page refresh"
                ]
            },
            {
                "category": "📝 Task Management UI",
                "tests": [
                    "Add Task section is visible",
                    "Task title input field works",
                    "Task description textarea works",
                    "Add Task button creates new task",
                    "New tasks appear in task list immediately",
                    "Task list shows 'No tasks available' when empty",
                    "Each task displays title, description, and status",
                    "Complete button only shows for Pending tasks",
                    "Delete button shows for all tasks",
                    "Task status updates immediately when completed",
                    "Task disappears immediately when deleted"
                ]
            },
            {
                "category": "🔄 State Management",
                "tests": [
                    "Session state persists across page interactions",
                    "User remains logged in during task operations",
                    "Page reruns (st.rerun()) work correctly",
                    "No duplicate tasks appear after rerun",
                    "Logout clears all session data"
                ]
            },
            {
                "category": "⚡ Performance & UX",
                "tests": [
                    "API calls complete in reasonable time (<2s)",
                    "Loading states are clear (if any)",
                    "No console errors in browser",
                    "Buttons are clickable and responsive",
                    "Form inputs are clear and labeled",
                    "Error messages are user-friendly",
                    "Success messages are clear"
                ]
            },
            {
                "category": "♿ Accessibility",
                "tests": [
                    "All form inputs have labels",
                    "Buttons have descriptive text",
                    "Color contrast is sufficient",
                    "Keyboard navigation works",
                    "Screen reader compatible (test with screen reader)",
                    "Form validation messages are announced"
                ]
            },
            {
                "category": "🐛 Edge Cases & Error Handling",
                "tests": [
                    "Backend offline - shows error message",
                    "Network timeout - handles gracefully",
                    "Very long task titles - displays correctly",
                    "Special characters in tasks - handled properly",
                    "Multiple rapid clicks - no duplicate actions",
                    "Empty task title/description - validation",
                    "Unicode characters (emoji, non-English) - work correctly"
                ]
            },
            {
                "category": "🔒 Security (Frontend)",
                "tests": [
                    "Password not visible in browser DevTools",
                    "No sensitive data in URL parameters",
                    "No credentials in browser console logs",
                    "XSS protection - test with <script> in task title",
                    "CSRF protection (if implemented)"
                ]
            }
        ]
        
        for section in checklist:
            print(f"\n{section['category']}")
            print("-" * 70)
            for idx, test in enumerate(section['tests'], 1):
                print(f"  [ ] {idx}. {test}")
        
        print("\n" + "="*70)
    
    def print_frontend_issues(self):
        """Document known frontend issues"""
        print("\n" + "="*70)
        print("🐛 IDENTIFIED FRONTEND ISSUES & IMPROVEMENTS")
        print("="*70 + "\n")
        
        issues = [
            {
                "severity": "HIGH",
                "issue": "No error handling for failed API calls",
                "location": "frontend/app.py - all requests",
                "impact": "App crashes if backend is down or returns error",
                "recommendation": "Wrap all requests in try-except blocks and show error messages"
            },
            {
                "severity": "HIGH",
                "issue": "No loading states during API calls",
                "location": "frontend/app.py - task operations",
                "impact": "User doesn't know if action is processing",
                "recommendation": "Add st.spinner() for all API calls"
            },
            {
                "severity": "MEDIUM",
                "issue": "Button labels use task IDs",
                "location": "frontend/app.py - Complete/Delete buttons",
                "impact": "Confusing UX - buttons show 'Complete 123' instead of 'Complete'",
                "recommendation": "Use clearer button labels or icons"
            },
            {
                "severity": "MEDIUM",
                "issue": "No confirmation for delete action",
                "location": "frontend/app.py - delete task",
                "impact": "Accidental deletions with no undo",
                "recommendation": "Add confirmation dialog before deletion"
            },
            {
                "severity": "MEDIUM",
                "issue": "No input validation on frontend",
                "location": "frontend/app.py - all forms",
                "impact": "Can submit empty forms, causing API errors",
                "recommendation": "Add client-side validation before API calls"
            },
            {
                "severity": "LOW",
                "issue": "No logout confirmation",
                "location": "frontend/app.py - logout button",
                "impact": "Accidental logout loses unsaved work",
                "recommendation": "Add confirmation dialog"
            },
            {
                "severity": "LOW",
                "issue": "Completed button still shows after completion",
                "location": "frontend/app.py - task display loop",
                "impact": "Minor UI confusion during re-render",
                "recommendation": "Hide immediately or show loading state"
            },
            {
                "severity": "INFO",
                "issue": "No pagination for large task lists",
                "location": "frontend/app.py - task list",
                "impact": "Performance issues with many tasks",
                "recommendation": "Implement pagination or infinite scroll"
            },
            {
                "severity": "INFO",
                "issue": "No search/filter functionality",
                "location": "frontend/app.py - dashboard",
                "impact": "Hard to find specific tasks",
                "recommendation": "Add search and status filter"
            },
            {
                "severity": "INFO",
                "issue": "No task editing capability",
                "location": "frontend/app.py - missing feature",
                "impact": "Cannot modify tasks after creation",
                "recommendation": "Add edit task endpoint and UI"
            }
        ]
        
        for issue in issues:
            print(f"[{issue['severity']}] {issue['issue']}")
            print(f"    Location: {issue['location']}")
            print(f"    Impact: {issue['impact']}")
            print(f"    Fix: {issue['recommendation']}")
            print()
    
    def generate_test_report(self):
        """Generate summary test report"""
        print("\n" + "="*70)
        print("TEST EXECUTION SUMMARY")
        print("="*70 + "\n")
        
        total = len(self.test_results)
        passed = len([t for t in self.test_results if t["status"] == "PASS"])
        failed = len([t for t in self.test_results if t["status"] == "FAIL"])
        warnings = len([t for t in self.test_results if t["status"] == "WARN"])
        
        print(f"Total Tests: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"⚠️  Warnings: {warnings}")
        
        if total > 0:
            pass_rate = (passed / total) * 100
            print(f"\nPass Rate: {pass_rate:.1f}%")
        
        if failed > 0:
            print("\n❌ Failed Tests:")
            for result in self.test_results:
                if result["status"] == "FAIL":
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n" + "="*70)


def main():
    """Main test execution"""
    print("\n" + "="*70)
    print("FRONTEND INTEGRATION TEST SUITE")
    print("Task Manager Application - Senior QA Testing")
    print("="*70)
    
    tester = FrontendTestHelper()
    
    # Run automated tests
    if tester.test_api_connectivity():
        tester.test_registration_flow()
        tester.test_login_flow()
        tester.test_task_operations_flow()
        tester.test_dashboard_metrics()
    
    # Print manual testing guide
    tester.print_manual_test_checklist()
    
    # Print identified issues
    tester.print_frontend_issues()
    
    # Generate report
    tester.generate_test_report()
    
    print("\n" + "="*70)
    print("NEXT STEPS:")
    print("="*70)
    print("1. Start backend: uvicorn backend.main:app --port 8001")
    print("2. Start frontend: streamlit run frontend/app.py")
    print("3. Run automated tests: python test_frontend_manual.py")
    print("4. Perform manual testing using the checklist above")
    print("5. Document any additional bugs found")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
