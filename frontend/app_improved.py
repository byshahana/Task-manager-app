"""
Improved Task Manager Frontend with QA Recommendations
- Enhanced error handling
- Better UX with loading states
- Input validation
- Confirmation dialogs
- Better button labels
"""

import streamlit as st
import requests
from typing import Optional

API_URL = "http://127.0.0.1:8001"

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = ""


# -------------------------
# HELPER FUNCTIONS
# -------------------------

def check_api_health() -> bool:
    """Check if API is accessible"""
    try:
        response = requests.get(f"{API_URL}/", timeout=3)
        return response.status_code == 200
    except:
        return False


def safe_api_call(func):
    """Decorator for safe API calls with error handling"""
    def wrapper(*args, **kwargs):
        try:
            with st.spinner('Processing...'):
                return func(*args, **kwargs)
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend server. Please ensure it's running.")
            return None
        except requests.exceptions.Timeout:
            st.error("⏱️ Request timed out. Please try again.")
            return None
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
            return None
    return wrapper


@safe_api_call
def register_user(username: str, password: str) -> Optional[dict]:
    """Register a new user"""
    response = requests.post(
        f"{API_URL}/auth/register",
        json={"username": username, "password": password},
        timeout=5
    )
    return response.json()


@safe_api_call
def login_user(username: str, password: str) -> Optional[dict]:
    """Login user"""
    response = requests.post(
        f"{API_URL}/auth/login",
        json={"username": username, "password": password},
        timeout=5
    )
    return response.json()


@safe_api_call
def get_user_tasks(user_id: int) -> Optional[list]:
    """Get all tasks for a user"""
    response = requests.get(
        f"{API_URL}/tasks/{user_id}",
        timeout=5
    )
    return response.json()


@safe_api_call
def create_task(user_id: int, title: str, description: str) -> Optional[dict]:
    """Create a new task"""
    response = requests.post(
        f"{API_URL}/tasks/{user_id}",
        json={"title": title, "description": description},
        timeout=5
    )
    return response.json()


@safe_api_call
def complete_task(task_id: int) -> Optional[dict]:
    """Mark task as completed"""
    response = requests.put(
        f"{API_URL}/tasks/complete/{task_id}",
        timeout=5
    )
    return response.json()


@safe_api_call
def delete_task(task_id: int) -> Optional[dict]:
    """Delete a task"""
    response = requests.delete(
        f"{API_URL}/tasks/{task_id}",
        timeout=5
    )
    return response.json()


# -------------------------
# VALIDATION FUNCTIONS
# -------------------------

def validate_username(username: str) -> tuple[bool, str]:
    """Validate username input"""
    if not username or len(username.strip()) == 0:
        return False, "Username cannot be empty"
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    if len(username) > 50:
        return False, "Username must be less than 50 characters"
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password input"""
    if not password or len(password.strip()) == 0:
        return False, "Password cannot be empty"
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    return True, ""


def validate_task_title(title: str) -> tuple[bool, str]:
    """Validate task title"""
    if not title or len(title.strip()) == 0:
        return False, "Task title cannot be empty"
    if len(title) > 200:
        return False, "Task title must be less than 200 characters"
    return True, ""


# -------------------------
# API HEALTH CHECK
# -------------------------

# Check API health on startup
if not check_api_health():
    st.error("⚠️ Backend API is not responding. Please start the server:")
    st.code("uvicorn backend.main:app --port 8001")
    st.stop()


# -------------------------
# LOGIN / REGISTER PAGE
# -------------------------

if not st.session_state.logged_in:

    st.title("📝 Task Manager")
    
    # Add connection status indicator
    if check_api_health():
        st.success("✅ Connected to backend")
    else:
        st.error("❌ Backend disconnected")

    menu = st.sidebar.selectbox(
        "Menu",
        ["Login", "Register"]
    )

    if menu == "Register":

        st.subheader("📋 Create Account")

        username = st.text_input(
            "Username",
            max_chars=50,
            help="Username must be at least 3 characters"
        )
        password = st.text_input(
            "Password",
            type="password",
            help="Password must be at least 6 characters"
        )

        if st.button("Register", type="primary"):
            
            # Validate inputs
            valid_user, user_msg = validate_username(username)
            valid_pass, pass_msg = validate_password(password)
            
            if not valid_user:
                st.error(f"❌ {user_msg}")
            elif not valid_pass:
                st.error(f"❌ {pass_msg}")
            else:
                # Attempt registration
                result = register_user(username, password)
                
                if result:
                    if result.get("message") == "Registration Successful":
                        st.success("✅ Registration successful! Please login.")
                    elif result.get("message") == "Username already exists":
                        st.warning("⚠️ Username already exists. Please choose another.")
                    else:
                        st.error(f"❌ {result.get('message', 'Registration failed')}")

    elif menu == "Login":

        st.subheader("🔐 Login")

        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login", type="primary"):
            
            # Validate inputs
            valid_user, user_msg = validate_username(username)
            valid_pass, pass_msg = validate_password(password)
            
            if not valid_user:
                st.error(f"❌ {user_msg}")
            elif not valid_pass:
                st.error(f"❌ {pass_msg}")
            else:
                # Attempt login
                result = login_user(username, password)
                
                if result:
                    if result.get("message") == "Login Successful":
                        st.session_state.logged_in = True
                        st.session_state.user_id = result.get("user_id")
                        st.session_state.username = username
                        st.success("✅ Login successful!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials. Please try again.")


# -------------------------
# DASHBOARD
# -------------------------

else:

    st.sidebar.success(
        f"👤 Welcome, **{st.session_state.username}**"
    )

    if st.sidebar.button("🚪 Logout", type="secondary"):
        # Confirmation using session state
        if st.sidebar.button("⚠️ Confirm Logout"):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.username = ""
            st.rerun()

    st.title("📊 Task Manager Dashboard")

    user_id = st.session_state.user_id

    # Fetch tasks with error handling
    tasks = get_user_tasks(user_id)
    
    if tasks is None:
        st.error("❌ Failed to load tasks. Please refresh the page.")
        tasks = []

    # Calculate metrics
    total_tasks = len(tasks)
    pending_tasks = len([t for t in tasks if t["status"] == "Pending"])
    completed_tasks = len([t for t in tasks if t["status"] == "Completed"])

    # Display metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "📚 Total Tasks",
        total_tasks
    )

    col2.metric(
        "⏳ Pending Tasks",
        pending_tasks,
        delta=None
    )

    col3.metric(
        "✅ Completed Tasks",
        completed_tasks,
        delta=None
    )

    st.divider()

    # -------------------------
    # ADD NEW TASK
    # -------------------------

    st.subheader("➕ Add New Task")

    with st.form("add_task_form", clear_on_submit=True):
        title = st.text_input(
            "Task Title*",
            max_chars=200,
            help="Required. Maximum 200 characters."
        )
        
        description = st.text_area(
            "Description",
            max_chars=1000,
            help="Optional. Maximum 1000 characters."
        )
        
        submitted = st.form_submit_button(
            "Add Task",
            type="primary"
        )
        
        if submitted:
            valid_title, title_msg = validate_task_title(title)
            
            if not valid_title:
                st.error(f"❌ {title_msg}")
            else:
                result = create_task(user_id, title.strip(), description.strip())
                
                if result:
                    st.success("✅ Task created successfully!")
                    st.rerun()

    st.divider()

    # -------------------------
    # TASK LIST
    # -------------------------

    st.subheader("📋 My Tasks")
    
    # Add filter
    status_filter = st.radio(
        "Filter by status:",
        ["All", "Pending", "Completed"],
        horizontal=True
    )
    
    # Filter tasks
    filtered_tasks = tasks
    if status_filter != "All":
        filtered_tasks = [t for t in tasks if t["status"] == status_filter]

    if len(filtered_tasks) == 0:
        if status_filter == "All":
            st.info("📭 No tasks available. Create your first task above!")
        else:
            st.info(f"📭 No {status_filter.lower()} tasks.")
    else:
        for idx, task in enumerate(filtered_tasks):

            with st.container():
                
                # Task header with status badge
                status_emoji = "⏳" if task['status'] == "Pending" else "✅"
                st.markdown(f"### {status_emoji} {task['title']}")
                
                # Task details
                if task.get("description"):
                    st.write(task["description"])
                else:
                    st.write("*No description*")
                
                # Task metadata
                st.caption(f"Status: **{task['status']}** | ID: {task['id']}")
                
                # Action buttons
                col1, col2, col3 = st.columns([1, 1, 4])
                
                # Complete button (only for pending tasks)
                if task["status"] == "Pending":
                    if col1.button(
                        "✅ Complete",
                        key=f"complete_{task['id']}",
                        type="secondary"
                    ):
                        result = complete_task(task['id'])
                        if result:
                            st.success("✅ Task marked as completed!")
                            st.rerun()
                
                # Delete button with confirmation
                if col2.button(
                    "🗑️ Delete",
                    key=f"delete_{task['id']}",
                    type="secondary"
                ):
                    # Use session state for confirmation
                    st.session_state[f"confirm_delete_{task['id']}"] = True
                
                # Confirmation dialog
                if st.session_state.get(f"confirm_delete_{task['id']}", False):
                    st.warning(f"⚠️ Are you sure you want to delete '{task['title']}'?")
                    
                    conf_col1, conf_col2, conf_col3 = st.columns([1, 1, 4])
                    
                    if conf_col1.button(
                        "Yes, Delete",
                        key=f"confirm_yes_{task['id']}",
                        type="primary"
                    ):
                        result = delete_task(task['id'])
                        if result:
                            st.success("✅ Task deleted successfully!")
                            # Clear confirmation state
                            st.session_state[f"confirm_delete_{task['id']}"] = False
                            st.rerun()
                    
                    if conf_col2.button(
                        "Cancel",
                        key=f"confirm_no_{task['id']}"
                    ):
                        # Clear confirmation state
                        st.session_state[f"confirm_delete_{task['id']}"] = False
                        st.rerun()

                st.divider()

    # -------------------------
    # FOOTER
    # -------------------------
    
    st.sidebar.divider()
    st.sidebar.caption("💡 Tips:")
    st.sidebar.caption("• Click Complete to mark pending tasks as done")
    st.sidebar.caption("• Use Delete to remove tasks permanently")
    st.sidebar.caption("• Filter tasks by status for better organization")
