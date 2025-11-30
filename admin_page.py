import time
import streamlit as st
import pandas as pd
import numpy as np
from auth import register_user
from database import get_connection


def admin_dashboard():
    st.title("Admin Dashboard")

    admin_user = st.session_state.get("username")
    if not admin_user or st.session_state.get("role") != "Admin":
        st.error("You are not authorized to view this page.")
        return

    # User Management
    st.subheader("Create New User Account")

    # Initialize reset version for user creation form
    if "admin_user_form_version" not in st.session_state:
        st.session_state.admin_user_form_version = 0

    form_version = st.session_state.admin_user_form_version

    # Input fields
    new_username = st.text_input("New Username", key=f"admin_new_username_{form_version}")
    new_password = st.text_input("New Password", type="password", key=f"admin_new_password_{form_version}")
    new_role = st.selectbox(
        "Role",
        ["Client", "Support"],
        key=f"admin_new_role_{form_version}",
    )

    if st.button("Create User", key=f"admin_create_user_btn_{form_version}"):
        msg_box = st.empty()
        
        if not new_username or not new_password:
            msg_box.error("Username and password are required.")
            time.sleep(4)
            msg_box.empty()
        else:
            created = register_user(new_username, new_password, new_role)
            if created:
                msg_box.success(
                    f"User '{new_username}' created successfully with role '{new_role}'."
                )
                st.session_state.admin_user_form_version += 1  # Increment to reset form
                time.sleep(4)
                msg_box.empty()
                st.rerun()
            else:
                msg_box.error(f"Username '{new_username}' already exists.")
                time.sleep(4)
                msg_box.empty()


    st.markdown("---")

    # System Query Summary
    st.subheader("System-wide Query Summary")

    conn = get_connection()
    df = pd.read_sql("SELECT * FROM queries", conn)
    conn.close()

    if df.empty:
        st.info("No queries found in the system yet.")
        return

    df["query_created_time"] = pd.to_datetime(df["query_created_time"])
    df["query_closed_time"] = pd.to_datetime(df["query_closed_time"])

    df["resolution_hours"] = np.nan
    closed_mask = (
        df["status"].eq("Closed")
        & df["query_created_time"].notna()
        & df["query_closed_time"].notna()
    )

    df.loc[closed_mask, "resolution_hours"] = (
        (df.loc[closed_mask, "query_closed_time"] - df.loc[closed_mask, "query_created_time"])
        .dt.total_seconds()
        / 3600.0
    )

    total_queries = len(df)
    open_queries = (df["status"] == "Open").sum()
    closed_queries = (df["status"] == "Closed").sum()
    avg_resolution_hours = df.loc[closed_mask, "resolution_hours"].mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Queries", total_queries)
    c2.metric("Open Queries", open_queries)
    c3.metric("Closed Queries", closed_queries)
    c4.metric(
        "Avg Resolution (hrs)",
        f"{avg_resolution_hours:.1f}" if not np.isnan(avg_resolution_hours) else "N/A",
    )

    st.markdown("### All Queries")

    display_cols = [
        "query_id",
        "username",          
        "mail_id",
        "mobile_number",
        "query_heading",
        "status",
        "query_created_time",
        "query_closed_time",
        "closed_by",         
        "resolution_hours",
    ]
    display_cols = [c for c in display_cols if c in df.columns]

    st.dataframe(
        df[display_cols].sort_values("query_created_time", ascending=False),
        use_container_width=True,
    )
