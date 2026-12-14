from datetime import datetime

import streamlit as st
from html import escape

from app import get_agent_executor
from langchain_core.callbacks import BaseCallbackHandler

from datetime import datetime
from zoneinfo import ZoneInfo



st.set_page_config(page_title="AI Agent", page_icon="✦", layout="wide")

st.markdown(
    """
<style>

/* =========================================
   MINIMAL AI AGENT — LIGHT / DARK THEMES
   ========================================= */

/* Main application */
.stApp,
[data-testid="stAppViewContainer"] {
    background: var(--background-color) !important;
    color: var(--text-color) !important;
}

/* Header */
[data-testid="stHeader"] {
    background: var(--background-color) !important;
}

/* Main content */
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}

/* Title */
h1 {
    color: var(--text-color) !important;
    font-size: 1.5rem !important;
    font-weight: 650 !important;
    letter-spacing: -0.7px;
    margin-bottom: 2.5rem;
}

/* =========================================
   CHAT MESSAGES
   ========================================= */



/* User message */
.user-bubble {
    display: block;
    width: fit-content;
    max-width: 85%;
    margin-left: auto;
    padding: 0.65rem 1rem;

    background: var(--text-color);
    color: var(--background-color);

    border-radius: 18px 18px 4px 18px;

    font-size: 1.05rem;
    line-height: 1.65;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

/* User metadata */
.user-meta {
    text-align: right;
    padding-right: 0.25rem;
    margin-bottom: 0.45rem;
    font-size: 0.72rem;
    opacity: 0.65;
}


/* User message text */
div[class*="st-key-user_bubble_"] p,
div[class*="st-key-user_bubble_"] li,
div[class*="st-key-user_bubble_"] span {
    color: var(--background-color) !important;
    font-size: 1.05rem;
    line-height: 1.6;
}

/* User timestamp */
.user-meta {
    text-align: right;
    padding-right: 0.25rem;
    margin-bottom: 0.4rem;
    font-size: 0.72rem;
    opacity: 0.65;
}


div[class*="st-key-user_bubble_"] p,
div[class*="st-key-user_bubble_"] li {
    color: var(--background-color) !important;
}

/* Assistant bubble */
div[class*="st-key-assistant_bubble_"] {
    max-width: 100%;
    margin: 0;
    padding: 0.65rem 1rem;
    border: 1px solid color-mix(
        in srgb, var(--text-color) 10%, transparent
    );
    border-radius: 16px;
    background: var(--secondary-background-color);
    color: var(--text-color);
}

div[class*="st-key-assistant_bubble_"] p,
div[class*="st-key-assistant_bubble_"] li {
    color: var(--text-color) !important;
    font-size: 1.1rem;
    line-height: 1.7;
}

/* Message metadata */
.message-meta {
    color: color-mix(
        in srgb, var(--text-color) 55%, transparent
    );
    font-size: 0.75rem;
    margin: 0 0 0.5rem 0;
}

.user-meta {
    text-align: right;
    padding-right: 0.25rem;
}

.assistant-meta {
    display: flex;
    align-items: center;
    gap: 0.55rem;
}

.assistant-avatar {
    display: inline-flex;
    width: 28px;
    height: 28px;
    align-items: center;
    justify-content: center;
    border-radius: 9px;
    background: var(--text-color);
    color: var(--background-color);
    font-size: 1rem;
}

.assistant-name {
    color: var(--text-color);
    font-weight: 600;
}



/* =========================================
   BOTTOM CHAT INPUT AREA
   ========================================= */

/* Remove the unwanted black bottom region */
[data-testid="stBottom"] {
    background: var(--background-color) !important;
    border-top: 1px solid color-mix(
        in srgb, var(--text-color) 8%, transparent
    );
}

/* Remove Streamlit's bottom gradient */
[data-testid="stBottom"]::before {
    background: var(--background-color) !important;
}

/* Center the input area */
[data-testid="stBottomBlockContainer"] {
    max-width: 1100px !important;
    padding-top: 0.8rem !important;
    padding-bottom: 1.25rem !important;
}

/* Input container */
[data-testid="stChatInput"] {
    background: var(--secondary-background-color) !important;
    border: 1px solid color-mix(
        in srgb, var(--text-color) 15%, transparent
    ) !important;
    border-radius: 16px !important;
    box-shadow: 0 3px 14px color-mix(
        in srgb, var(--text-color) 6%, transparent
    ) !important;
    transition: border-color 0.2s ease,
                box-shadow 0.2s ease;
}

/* Input focus */
[data-testid="stChatInput"]:focus-within {
    border-color: var(--primary-color) !important;
    box-shadow: 0 0 0 1px var(--primary-color) !important;
}

/* Actual text input */
[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: var(--text-color) !important;
    caret-color: var(--primary-color);
}

/* Placeholder */
[data-testid="stChatInput"] textarea::placeholder {
    color: color-mix(
        in srgb, var(--text-color) 45%, transparent
    ) !important;
}

/* Send button */
[data-testid="stChatInput"] button {
    color: var(--text-color) !important;
    background: transparent !important;
    border-radius: 10px !important;
}

/* Hide unnecessary interface elements */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

/* Smooth transitions */
.stApp,
[data-testid="stChatInput"],
div[class*="st-key-user_bubble_"],
div[class*="st-key-assistant_bubble_"] {
    transition: background-color 0.2s ease,
                color 0.2s ease,
                border-color 0.2s ease;
}
</style>
    """,
    unsafe_allow_html=True,
)


class AgentActivityCallback(BaseCallbackHandler):

    def __init__(self, activity):
        self.activity = activity

    def on_tool_start(self, serialized, input_str, **kwargs):
        tool_name = (serialized or {}).get("name", "Tool")

        # Give tools friendly names
        if "tavily" in tool_name.lower():
            label = "Web search"
        else:
            label = tool_name.replace("_", " ").title()

        self.activity.write(f"↳ **{label}** — Running")

    def on_tool_end(self, output, **kwargs):
        self.activity.write("✓ Tool completed successfully")

    def on_tool_error(self, error, **kwargs):
        self.activity.write(f"⚠ Tool failed: {error}")



st.title("AI Agent")

if "messages" not in st.session_state:
    st.session_state.messages = []



def display_message(role: str, content: str, index: int, timestamp: str) -> None:

    if role == "user":
        columns = st.columns([1, 1.35])

        with columns[1]:
            st.markdown(
                f'<div class="message-meta user-meta">'
                f'You&nbsp;&nbsp;{timestamp}</div>',
                unsafe_allow_html=True,
            )

            st.markdown(
                f'<div class="user-bubble">{escape(content)}</div>',
                unsafe_allow_html=True,
            )

        return

    columns = st.columns([0.3, 15, 0.3])

    with columns[1]:
        st.markdown(
            '<div class="message-meta assistant-meta">'
            '<span class="assistant-avatar">✳</span>'
            '<span class="assistant-name">AI Agent</span>'
            f'<span>{timestamp}</span></div>',
            unsafe_allow_html=True,
        )

        with st.container(key=f"assistant_bubble_{index}"):
            st.markdown(content)



for index, message in enumerate(st.session_state.messages):
    display_message(
        message["role"],
        message["content"],
        index,
        message.get("timestamp", ""),
    )



if question := st.chat_input("Ask a question"):

    timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%I:%M %p")

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": question,
        "timestamp": timestamp,
    })

    display_message(
        "user",
        question,
        len(st.session_state.messages) - 1,
        timestamp,
    )

    columns = st.columns([0.3, 15, 0.3])

    with columns[1]:

        try:
            with st.status(
                "Working on your request...",
                expanded=True
            ) as activity:

                callback = AgentActivityCallback(activity)

                activity.write("Understanding your request...")

                response = get_agent_executor().invoke(
                    {"input": question},
                    config={"callbacks": [callback]}
                )

                activity.write("Preparing your answer...")

                activity.update(
                    label="Completed",
                    state="complete",
                    expanded=False
                )

            # Display final answer
            answer = response["output"]

            timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%I:%M %p")
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "timestamp": timestamp,
            })

            display_message(
                "assistant",
                answer,
                len(st.session_state.messages) - 1,
                timestamp,
            )

        except Exception as e:
            st.error(f"Agent error: {e}")



