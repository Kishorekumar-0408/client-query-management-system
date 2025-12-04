import time
import streamlit as st
from auth import login_user, ensure_admin_exists
from client_page import client_page
from support_page import support_dashboard
from admin_page import admin_dashboard

# Default admin exists (admin / Admin@123)
ensure_admin_exists()

# Session State Initialization 
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.role = None
    st.session_state.username = None

# Sidebar Layout 
st.sidebar.title("User Panel")

if st.session_state.authenticated:
    # Show logged-in info & logout
    st.sidebar.success(
        f"Logged in as **{st.session_state.username}** ({st.session_state.role})"
    )

    if st.sidebar.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.session_state.role = None
        st.session_state.username = None
        st.rerun()
else:
    # When not logged in, keep sidebar minimal
    st.sidebar.caption("Please log in to access the system.")

#  Main Content
if not st.session_state.authenticated:

    # Centered layout: 3 columns, middle one is wider
    col_left, col_center, col_right = st.columns([1, 3, 1])

    with col_center:
        st.markdown("""
            <div style="
                padding: 40px;
                border-radius: 12px;
                border: 1px solid #e0e0e0;
                box-shadow: 0px 4px 15px rgba(0,0,0,0.10);
                background-color: #000000;
                max-width: 450px;
                margin-left: auto;
                margin-right: auto;
                margin-top: 80px;
            ">
                <h2 style="text-align: center; margin-bottom: 20px;">
                    Client Query Management System
                </h2>
        """, unsafe_allow_html=True)

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        login_clicked = st.button("Login", use_container_width=True)

        if login_clicked:
            msg_box = st.empty()
            if not username or not password:
                msg_box.error("Please enter both username and password.")
                time.sleep(4)
                msg_box.empty()
            else:
                role = login_user(username, password)

                if role:
                    st.session_state.authenticated = True
                    st.session_state.role = role
                    st.session_state.username = username
                    st.rerun()
                else:
                    msg_box.error("❌ Invalid credentials")
                    time.sleep(4)
                    msg_box.empty()

        st.markdown("</div>", unsafe_allow_html=True)


else:
    # Authenticated: route by role 
    current_role = st.session_state.role  

    if current_role == "Client":
        client_page()
    elif current_role == "Support":
        support_dashboard()
    elif current_role == "Admin":
        admin_dashboard()
    else:
        st.error("Unknown role. Please contact the administrator.")
