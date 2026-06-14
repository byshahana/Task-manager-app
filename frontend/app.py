import streamlit as st
import requests

API_URL = "http://127.0.0.1:8001"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = ""


# -------------------------
# LOGIN / REGISTER PAGE
# -------------------------

if not st.session_state.logged_in:

    st.title("Task Manager")

    menu = st.sidebar.selectbox(
        "Menu",
        ["Login", "Register"]
    )

    if menu == "Register":

        st.subheader("Register")

        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Register"):

            response = requests.post(
                f"{API_URL}/auth/register",
                json={
                    "username": username,
                    "password": password
                }
            )

            st.success(
                response.json()["message"]
            )

    elif menu == "Login":

        st.subheader("Login")

        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            response = requests.post(
                f"{API_URL}/auth/login",
                json={
                    "username": username,
                    "password": password
                }
            )

            data = response.json()

            if data["message"] == "Login Successful":

                st.session_state.logged_in = True
                st.session_state.user_id = data["user_id"]
                st.session_state.username = username

                st.rerun()

            else:
                st.error("Invalid Credentials")


# -------------------------
# DASHBOARD
# -------------------------

else:

    st.sidebar.success(
        f"Welcome {st.session_state.username}"
    )

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.username = ""

        st.rerun()

    st.title("Task Manager Dashboard")

    user_id = st.session_state.user_id

    tasks = requests.get(
        f"{API_URL}/tasks/{user_id}"
    ).json()

    total_tasks = len(tasks)

    pending_tasks = len(
        [
            t for t in tasks
            if t["status"] == "Pending"
        ]
    )

    completed_tasks = len(
        [
            t for t in tasks
            if t["status"] == "Completed"
        ]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Tasks",
        total_tasks
    )

    col2.metric(
        "Pending Tasks",
        pending_tasks
    )

    col3.metric(
        "Completed Tasks",
        completed_tasks
    )

    st.divider()

    st.subheader("Add New Task")

    title = st.text_input("Task Title")

    description = st.text_area(
        "Description"
    )

    if st.button("Add Task"):

        requests.post(
            f"{API_URL}/tasks/{user_id}",
            json={
                "title": title,
                "description": description
            }
        )

        st.rerun()

    st.divider()

    st.subheader("My Tasks")

    tasks = requests.get(
        f"{API_URL}/tasks/{user_id}"
    ).json()

    if len(tasks) == 0:

        st.info(
            "No tasks available"
        )

    for task in tasks:

        with st.container():

            st.write(
                f"### {task['title']}"
            )

            st.write(
                task["description"]
            )

            st.write(
                f"Status: {task['status']}"
            )

            col1, col2 = st.columns(2)

            if (
                task["status"]
                == "Pending"
            ):

                if col1.button(
                    f"Complete {task['id']}"
                ):

                    requests.put(
                        f"{API_URL}/tasks/complete/{task['id']}"
                    )

                    st.rerun()

            if col2.button(
                f"Delete {task['id']}"
            ):

                requests.delete(
                    f"{API_URL}/tasks/{task['id']}"
                )

                st.rerun()

            st.divider()