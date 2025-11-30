import time
import streamlit as st
import pandas as pd
import numpy as np
from database import get_connection
from datetime import datetime
from chat_utils import render_chat_ui



def support_dashboard():
    st.title("Support Team Dashboard")

    # Logged-in support username
    support_user = st.session_state.get("username")
    if not support_user:
        st.error("No logged-in support user found. Please log in again.")
        return

    # Load data from MySQL
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM queries", conn)
    conn.close()

    if df.empty:
        st.info("No queries found in the system yet.")
        return

    #  datetime types 
    df["query_created_time"] = pd.to_datetime(df["query_created_time"])
    df["query_closed_time"] = pd.to_datetime(df["query_closed_time"])

    # Compute resolution time (in hours) for closed queries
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

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Queries", total_queries)
    col2.metric("Open Queries", open_queries)
    col3.metric("Closed Queries", closed_queries)
    col4.metric(
        "Avg Resolution (hrs)",
        f"{avg_resolution_hours:.1f}" if not np.isnan(avg_resolution_hours) else "N/A",
    )

    st.markdown("---")

    # Filters
    st.subheader("Filters")

    email_filter = st.text_input("Filter by Email (partial or full)")

    status_filter = st.selectbox(
        "Filter by Status",
        ["All", "Open", "Closed"],
        key="status_filter",
    )

    filtered_df = df.copy()

    if email_filter:
        filtered_df = filtered_df[
            filtered_df["mail_id"]
            .astype(str)
            .str.contains(email_filter, case=False, na=False)
        ]

    if status_filter != "All":
        filtered_df = filtered_df[filtered_df["status"] == status_filter]

    # Queries Table
    st.subheader("Queries")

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

    display_cols = [c for c in display_cols if c in filtered_df.columns]

    st.dataframe(
        filtered_df[display_cols].sort_values("query_created_time", ascending=False),
        use_container_width=True,
    )

    st.markdown("---")

    # Close Query Section 
    st.subheader("Close an Open Query")

    query_id = st.number_input(
        "Enter Query ID to Close",
        step=1,
        min_value=1,
        key="close_query_id",
    )

    if st.button("Close Query"):
        conn = get_connection()
        cur = conn.cursor(buffered=True)

        # Check the current status
        cur.execute(
            "SELECT status FROM queries WHERE query_id = %s",
            (int(query_id),),
        )
        row = cur.fetchone()

        msg_box = st.empty()

        if not row:
            cur.close()
            conn.close()
            msg_box.error(f"No query found with ID {int(query_id)}")
            time.sleep(4)
            msg_box.empty()
            return

        current_status = row[0]

        if current_status == "Closed":
            cur.close()
            conn.close()
            msg_box.warning(f"Query {int(query_id)} is already Closed.")
            time.sleep(4)
            msg_box.empty()
            return

        # update about who closed it
        cur.execute(
            """
            UPDATE queries
            SET status = 'Closed',
                query_closed_time = %s,
                closed_by = %s
            WHERE query_id = %s
            """,
            (datetime.now(), support_user, int(query_id)),
        )

        conn.commit()
        cur.close()
        conn.close()

        msg_box.success(f"Query {int(query_id)} marked as Closed by {support_user} ✅")
        time.sleep(4)
        msg_box.empty()

        # Refresh dashboard
        st.rerun()
        st.markdown("---")
    st.subheader("Chat with Clients")

    # Support can pick any query from filtered_df to chat about
    if filtered_df.empty:
        st.info("No queries to chat about.")
        return

    def _format_query_option_support(row):
        base = f"#{row['query_id']} - {row.get('query_heading', '')[:40]}"
        if "username" in row and row["username"]:
            base += f" (by {row['username']})"
        return base

    query_records = filtered_df.to_dict("records")

    selected_row = st.selectbox(
        "Select a query to open chat:",
        options=query_records,
        format_func=_format_query_option_support,
        key="support_chat_query_select",
    )

    if selected_row:
        selected_query_id = selected_row["query_id"]
        render_chat_ui(selected_query_id, role="Support", key_prefix="support")
