import time
import streamlit as st
from database import get_connection
from datetime import datetime
import pandas as pd
from chat_utils import render_chat_ui



def client_page():
    st.title("Client Query Submission")

    # Logged-in client username
    username = st.session_state.get("username")
    if not username:
        st.error("No logged-in user found. Please log in again.")
        return

    if "client_form_version" not in st.session_state:
        st.session_state.client_form_version = 0

    v = st.session_state.client_form_version

    form_key = f"client_query_form_{v}"
    mail_key = f"client_mail_{v}"
    mobile_key = f"client_mobile_{v}"
    heading_key = f"client_heading_{v}"
    desc_key = f"client_desc_{v}"

    # Query Submission Form 
    with st.form(form_key):
        mail = st.text_input("Email", key=mail_key)
        mobile = st.text_input("Mobile Number", key=mobile_key)
        heading = st.text_input("Query Heading", key=heading_key)
        desc = st.text_area("Query Description", key=desc_key)

        submitted = st.form_submit_button("Submit")

    if submitted:
        if not mail or not mobile or not heading or not desc:
            msg_box = st.empty()
            msg_box.warning("Please fill in all fields.")
            time.sleep(4)
            msg_box.empty()
            return

        conn = get_connection()
        cursor = conn.cursor()

        # Store the logged-in username with the query
        cursor.execute(
            """
            INSERT INTO queries
            (username, mail_id, mobile_number, query_heading, query_description, status, query_created_time)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (username, mail, mobile, heading, desc, "Open", datetime.now())
        )

        conn.commit()
        cursor.close()
        conn.close()

        msg_box = st.empty()
        msg_box.success("Query submitted successfully!")
        time.sleep(4)
        msg_box.empty()

        st.session_state.client_form_version += 1
        st.rerun()

    # Query Status Section
    st.markdown("---")
    st.subheader("Your Query Status")

    conn = get_connection()
    cursor = conn.cursor()

    # user's queries, including who closed them
    cursor.execute(
        """
        SELECT
            query_id,
            query_heading,
            status,
            query_created_time,
            query_closed_time,
            closed_by
        FROM queries
        WHERE username = %s
        ORDER BY query_created_time DESC
        """,
        (username,)
    )

    rows = cursor.fetchall()
    cols = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    if not rows:
        st.info("You have not raised any queries yet.")
    else:
        df = pd.DataFrame(rows, columns=cols)
        st.dataframe(df, use_container_width=True)
        # -------- Query Status Section --------
    st.markdown("---")
    st.subheader("Your Query Status")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            query_id,
            query_heading,
            status,
            query_created_time,
            query_closed_time,
            closed_by
        FROM queries
        WHERE username = %s
        ORDER BY query_created_time DESC
        """,
        (username,)
    )

    rows = cursor.fetchall()
    cols = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    if not rows:
        st.info("You have not raised any queries yet.")
        return

    df = pd.DataFrame(rows, columns=cols)
    st.dataframe(df, use_container_width=True)

    # -------- Chat Section for a Selected Query --------
    st.markdown("---")
    st.subheader("Chat with Support")

    # Let client choose a query to chat about
    # You can show both ID and heading in the label
    def _format_query_option(row):
        return f"#{row['query_id']} - {row['query_heading'][:40]}"

    # Create options as list of dict rows
    query_options = df.to_dict("records")
    selected_row = st.selectbox(
        "Select a query:",
        options=query_options,
        format_func=_format_query_option,
        key="client_chat_query_select",
    )

    if selected_row:
        selected_query_id = selected_row["query_id"]
        render_chat_ui(selected_query_id, role="Client", key_prefix="client")
