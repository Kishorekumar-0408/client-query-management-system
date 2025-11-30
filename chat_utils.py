# chat_utils.py
from datetime import datetime
import streamlit as st
from database import get_connection


def get_messages_for_query(query_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT sender_username, sender_role, message_text, sent_at
        FROM messages
        WHERE query_id = %s
        ORDER BY sent_at ASC
        """,
        (query_id,),
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def add_message(query_id: int, sender_username: str, sender_role: str, text: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO messages (query_id, sender_username, sender_role, message_text, sent_at)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (query_id, sender_username, sender_role, text, datetime.now()),
    )
    conn.commit()
    cur.close()
    conn.close()


def render_chat_ui(query_id: int, role: str, key_prefix: str = ""):
    """
    Shared chat UI for both client and support.
    role: 'Client' or 'Support'
    key_prefix: to keep keys unique across pages.
    """
    username = st.session_state.get("username")
    if not username:
        st.error("No logged-in user found. Please log in again.")
        return

    st.markdown(f"### 💬 Chat for Query #{query_id}")

    messages = get_messages_for_query(query_id)

    chat_container = st.container()
    with chat_container:
        if not messages:
            st.info("No messages yet. Start the conversation below.")
        else:
            for sender_username, sender_role, message_text, sent_at in messages:
                who = "You" if sender_username == username else f"{sender_username} ({sender_role})"
                st.markdown(
                    f"""
                    <div style="
                        border-radius: 8px; 
                        padding: 8px 12px; 
                        margin-bottom: 6px; 
                        background-color: {'#e6f4ff' if sender_username == username else '#f5f5f5'};
                    ">
                        <div style="font-size: 12px; color: #555;">
                            <b>{who}</b> &middot; {sent_at}
                        </div>
                        <div style="font-size: 14px; margin-top: 4px; color: #000000">
                            {message_text}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # -------- Versioned key to reset input after send --------
    version_key = f"{key_prefix}_chat_ver_{query_id}"
    if version_key not in st.session_state:
        st.session_state[version_key] = 0

    v = st.session_state[version_key]

    # Input for new message (key changes whenever v increments)
    new_msg = st.text_area(
        "Type your message:",
        key=f"{key_prefix}_chat_input_{query_id}_{v}",
        height=80,
    )

    if st.button("Send", key=f"{key_prefix}_chat_send_{query_id}"):
        if new_msg.strip():
            add_message(query_id, username, role, new_msg.strip())
            # bump version so a new widget key is used → empty field
            st.session_state[version_key] += 1
            st.rerun()
        else:
            st.warning("Cannot send an empty message.")
