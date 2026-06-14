#!/usr/bin/env python3
"""
Master QA Test Runner
Executes all tests and generates comprehensive report

Usage:
    python run_qa_tests.py

Prerequisites:
    1. Backend running: uvicorn backend.main:app --port 8001
    2. Install pytest: pip install pytest requests
"""

import subprocess
import sys
import os
import time
import requests
from datetime import datetime


def check_backend_running():
    """Check if backend is accessible"""
    try:
        response = requests.get("http://127.0.0.1:8001/", timeout=3)
        return response.status_code == 200
    except:
        return False


def print_header(title):
    """Print formatted header"""
    print("\n" + "="*80)
    print(title.center(80))
    print("="*80 + "\n")


def print_section(title):
    """Print section header"""
    print("\n" + "-"*80)
    print(title)
    print("-"*80 + "\n")


def main():
    print_header("TASK MANAGER APPLICATION - QA TEST SUITE")
    print(f"Test Execution Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"QA Engineer: Senior QA Tester")
    print(f"Environment: Development")
    
    # Check if backend is running
    print_section("1. ENVIRONMENT CHECK")
    
    print("Checking backend server...")
    if check_backend_running():
        print("✅ Backend server is running on http://127.0.0.1:8001")
    else:
        print("❌ Backend server is NOT running!")
        print("\nPlease start the backend server:")
        print("  uvicorn backend.main:app --port 8001")
        print("\nThen run this script again.")
        sys.exit(1)
    
    # Check if pytest is installed
    print("\nChecking pytest installation...")
    try:
        result = subprocess.run(
            ["pytest", "--version"],
            capture_output=True,
            text=True
        )
        print(f"✅ {result.stdout.strip()}")
    except FileNotFoundError:
        print("❌ pytest is not installed!")
        print("\nPlease install pytest:")
        print("  pip install pytest requests")
        sys.exit(1)
    
    # Run API Integration Tests
    print_section("2. API INTEGRATION TESTS")
    
    print("Running comprehensive API tests with pytest...\n")
    
    try:
        result = subprocess.run(
            [
                "pytest",
                "test_api_integration.py",
                "-v",
                "--tb=short",
                "--color=yes"
            ],
            capture_output=False
        )
        
        api_tests_passed = result.returncode == 0
        
    except Exception as e:
        print(f"❌ Error running API tests: {e}")
        api_tests_passed = False
    
    # Run Frontend Integration Tests
    print_section("3. FRONTEND INTEGRATION TESTS")
    
    print("Running frontend integration tests...\n")
    
    try:
        result = subprocess.run(
            ["python", "test_frontend_manual.py"],
            capture_output=False
        )
        
        frontend_tests_passed = result.returncode == 0
        
    except Exception as e:
        print(f"❌ Error running frontend tests: {e}")
        frontend_tests_passed = False
    
    # Generate Summary Report
    print_section("4. TEST EXECUTION SUMMARY")
    
    print(f"Test Completion Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    if api_tests_passed:
        print("✅ API Integration Tests: PASSED")
    else:
        print("⚠️  API Integration Tests: ISSUES FOUND (See details above)")
    
    if frontend_tests_passed:
        print("✅ Frontend Integration Tests: PASSED")
    else:
        print("⚠️  Frontend Integration Tests: ISSUES FOUND (See details above)")
    
    print()
    print_section("5. CRITICAL FINDINGS")
    
    print("🚨 SECURITY VULNERABILITIES IDENTIFIED:")
    print()
    print("1. CRITICAL: Passwords stored in plain text")
    print("   Location: backend/auth.py")
    print("   Risk: High - All user credentials compromised if database leaked")
    print("   Recommendation: Implement bcrypt/passlib password hashing immediately")
    print()
    print("2. HIGH: No JWT/token-based authentication")
    print("   Location: All API endpoints")
    print("   Risk: Medium - No way to verify user sessions, open to impersonation")
    print("   Recommendation: Implement JWT tokens for authenticated endpoints")
    print()
    print("3. MEDIUM: CORS allows all origins")
    print("   Location: backend/main.py")
    print("   Risk: Medium - Any website can make requests to your API")
    print("   Recommendation: Restrict CORS to specific frontend domain")
    print()
    print("4. LOW: No rate limiting")
    print("   Risk: Low - API vulnerable to abuse/DDoS")
    print("   Recommendation: Implement rate limiting on auth endpoints")
    print()
    
    print_section("6. FUNCTIONAL ISSUES")
    
    print("Frontend Issues:")
    print("  • No error handling for API failures")
    print("  • No loading states during API calls")
    print("  • No confirmation for destructive actions (delete)")
    print("  • Button labels include task IDs (confusing UX)")
    print("  • No input validation on client side")
    print()
    print("Backend Issues:")
    print("  • No pagination for task lists")
    print("  • Missing task update/edit endpoint")
    print("  • No proper HTTP status codes for errors")
    print("  • No request validation beyond Pydantic basics")
    print()
    
    print_section("7. RECOMMENDATIONS")
    
    recommendations = [
        "IMMEDIATE (Security):",
        "  1. Implement password hashing (bcrypt)",
        "  2. Add JWT authentication",
        "  3. Configure CORS properly",
        "",
        "HIGH PRIORITY (Functionality):",
        "  4. Add comprehensive error handling",
        "  5. Implement proper HTTP status codes",
        "  6. Add input validation and sanitization",
        "  7. Add confirmation dialogs for destructive actions",
        "",
        "MEDIUM PRIORITY (UX):",
        "  8. Add loading states and spinners",
        "  9. Improve button labels and UI text",
        "  10. Add task editing functionality",
        "  11. Implement search/filter for tasks",
        "",
        "LOW PRIORITY (Performance):",
        "  12. Add pagination for task lists",
        "  13. Implement caching where appropriate",
        "  14. Add rate limiting",
        "  15. Optimize database queries"
    ]
    
    for rec in recommendations:
        print(rec)
    
    print()
    print_section("8. NEXT STEPS")
    
    print("1. Review this QA report with the development team")
    print("2. Prioritize security fixes for immediate deployment")
    print("3. Create tickets for identified issues")
    print("4. Implement improvements in improved frontend (app_improved.py)")
    print("5. Re-test after fixes are implemented")
    print("6. Perform manual UAT testing using checklist")
    print("7. Consider penetration testing before production")
    print()
    
    print_header("QA TEST SUITE COMPLETED")
    
    print("📋 Test Artifacts Generated:")
    print("  • test_api_integration.py - Comprehensive API test suite")
    print("  • test_frontend_manual.py - Frontend integration tests")
    print("  • frontend/app_improved.py - Enhanced frontend with fixes")
    print()
    print("📖 For manual testing, refer to the checklist in:")
    print("  python test_frontend_manual.py")
    print()
    
    if not (api_tests_passed and frontend_tests_passed):
        print("⚠️  Some tests failed or found issues. Review the report above.")
        sys.exit(1)
    else:
        print("✅ All automated tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    main()
