import html
import os
import uuid

import httpx
import streamlit as st

DEFAULT_API_URL = os.getenv("NORTHSTAR_API_URL", "http://127.0.0.1:8000")

SUGGESTED_QUESTIONS = [
    ("Travel & Meals", "What is the meal allowance for 3 full days and 1 partial day of domestic travel?"),
    ("Expense Deadlines", "If my trip ended on 2026-03-01 and I submit on 2026-03-20, is it late?"),
    ("Security Policy", "What should I do if I suspect a phishing email?"),
    ("Leave Proration", "I joined with 7 months remaining in the year — how much annual leave do I get?"),
]

WELCOME_MESSAGE = (
    "Hi there — welcome to **Northstar Policy Desk**. Ask me anything about company "
    "policies, travel & meal allowances, expense deadlines, prorated leave, or IT refresh "
    "eligibility, and I will pull the exact rules and run the numbers for you."
)

st.set_page_config(
    page_title="Northstar · Policy Chat",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    :root {
        --sage-ivory: #E5E8CE;
        --sage-ivory-soft: #EEF0DC;
        --sage-canvas: #F4F5EB;
        --sage-forest: #789575;
        --sage-forest-deep: #617B5E;
        --sage-forest-tint: #D7DEC8;
        --sage-border: #CFD5B8;
        --sage-ink: #243025;
        --sage-muted: #566558;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--sage-ink);
        background: radial-gradient(circle at top right, #ECEFD9 0%, #F4F5EB 55%, #EFF1E2 100%);
    }

    header[data-testid="stHeader"] {
        background-color: rgba(244, 245, 235, 0.78);
        backdrop-filter: blur(10px);
    }

    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2.25rem;
        max-width: 880px;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #E5E8CE 0%, #DDE1C3 100%);
        border-right: 1px solid var(--sage-border);
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    .top-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: 0.9rem 1.25rem;
        background-color: rgba(229, 232, 206, 0.72);
        border: 1px solid var(--sage-border);
        border-radius: 18px;
        margin-bottom: 1.15rem;
        backdrop-filter: blur(6px);
        box-shadow: 0 4px 16px rgba(36, 48, 37, 0.04);
    }

    .top-brand-wrap {
        display: flex;
        align-items: center;
        gap: 0.85rem;
    }

    .brand-mark {
        width: 40px;
        height: 40px;
        border-radius: 12px;
        background: linear-gradient(135deg, #789575 0%, #617B5E 100%);
        color: #F8F9F0;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.15rem;
        box-shadow: 0 3px 10px rgba(120, 149, 117, 0.28);
        flex-shrink: 0;
    }

    .top-title {
        font-family: 'Fraunces', Georgia, serif;
        font-size: 1.38rem;
        font-weight: 600;
        color: var(--sage-ink);
        line-height: 1.15;
        margin: 0;
    }

    .top-subtitle {
        font-size: 0.81rem;
        color: var(--sage-muted);
        margin: 0.12rem 0 0 0;
    }

    .top-badges {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        flex-wrap: wrap;
        justify-content: flex-end;
    }

    .badge-sage {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.28rem 0.72rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        background-color: var(--sage-forest);
        color: #FAFBF3;
    }

    .badge-ivory {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.28rem 0.72rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        background-color: var(--sage-canvas);
        border: 1px solid var(--sage-border);
        color: var(--sage-ink);
    }

    .welcome-banner {
        text-align: center;
        padding: 1.35rem 1.25rem 0.65rem 1.25rem;
    }

    .welcome-heading {
        font-family: 'Fraunces', Georgia, serif;
        font-size: 1.72rem;
        font-weight: 500;
        color: var(--sage-ink);
        margin: 0 0 0.35rem 0;
    }

    .welcome-copy {
        font-size: 0.9rem;
        color: var(--sage-muted);
        max-width: 540px;
        margin: 0 auto 1rem auto;
        line-height: 1.55;
    }

    .sidebar-brand {
        font-family: 'Fraunces', Georgia, serif;
        font-size: 1.5rem;
        font-weight: 600;
        color: var(--sage-ink);
        margin-bottom: 0.08rem;
    }

    .sidebar-sub {
        font-size: 0.8rem;
        color: var(--sage-muted);
        margin-bottom: 0.85rem;
    }

    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.28rem 0.75rem;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 600;
        margin-bottom: 0.35rem;
    }

    .status-online {
        background-color: var(--sage-forest);
        color: #FAFBF3;
    }

    .status-offline {
        background-color: #B65A50;
        color: #FFF8F7;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.4rem;
        background-color: var(--sage-ivory);
        padding: 0.3rem;
        border-radius: 999px;
        border: 1px solid var(--sage-border);
        width: fit-content;
        margin-bottom: 1.15rem;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 999px;
        padding: 0.42rem 1.15rem;
        font-weight: 600;
        font-size: 0.85rem;
        color: var(--sage-muted);
        background-color: transparent;
    }

    .stTabs [aria-selected="true"] {
        background-color: var(--sage-forest) !important;
        color: #FAFBF3 !important;
        box-shadow: 0 2px 8px rgba(120, 149, 117, 0.25);
    }

    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    .stButton > button {
        border-radius: 14px;
        border: 1px solid var(--sage-border);
        background-color: var(--sage-ivory);
        color: var(--sage-ink);
        font-weight: 500;
        font-size: 0.85rem;
        line-height: 1.4;
        padding: 0.65rem 0.9rem;
        transition: all 0.18s ease;
        text-align: left;
        box-shadow: 0 1px 4px rgba(36, 48, 37, 0.04);
    }

    .stButton > button:hover {
        border-color: var(--sage-forest);
        background-color: var(--sage-forest-tint);
        color: var(--sage-ink);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(120, 149, 117, 0.16);
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #789575 0%, #678364 100%);
        border-color: var(--sage-forest-deep);
        color: #FAFBF3;
        font-weight: 600;
        text-align: center;
    }

    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #6A8667 0%, #5B7558 100%);
        border-color: var(--sage-forest-deep);
        color: #FFFFFF;
    }

    div[data-testid="stChatMessage"] {
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.85rem;
        transition: transform 0.15s ease;
    }

    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        flex-direction: row-reverse;
        background: linear-gradient(135deg, #789575 0%, #6A8767 100%);
        border: 1px solid #617B5E;
        border-radius: 20px 20px 6px 20px;
        max-width: 78%;
        margin-left: auto;
        box-shadow: 0 4px 14px rgba(120, 149, 117, 0.24);
    }

    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
        text-align: left;
    }

    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"],
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] * {
        color: #FCFDF7 !important;
        line-height: 1.55;
    }

    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageAvatarUser"] {
        background-color: var(--sage-ivory);
        color: var(--sage-ink);
        border: 1px solid rgba(255, 255, 255, 0.4);
    }

    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        background-color: var(--sage-ivory);
        border: 1px solid var(--sage-border);
        border-radius: 20px 20px 20px 6px;
        max-width: 85%;
        margin-right: auto;
        box-shadow: 0 3px 12px rgba(36, 48, 37, 0.06);
    }

    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"],
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"] * {
        color: var(--sage-ink);
        line-height: 1.62;
    }

    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageAvatarAssistant"] {
        background-color: var(--sage-forest);
        color: #FAFBF3;
    }

    div[data-testid="stChatInput"] {
        padding-top: 0.4rem;
    }

    div[data-testid="stChatInput"] > div {
        background-color: var(--sage-ivory);
        border: 1.5px solid var(--sage-border);
        border-radius: 22px;
        padding: 0.2rem 0.35rem;
        box-shadow: 0 4px 16px rgba(36, 48, 37, 0.06);
    }

    div[data-testid="stChatInput"] > div:focus-within {
        border-color: var(--sage-forest);
        box-shadow: 0 0 0 3px rgba(120, 149, 117, 0.22);
    }

    div[data-testid="stChatInput"] button {
        background-color: var(--sage-forest) !important;
        color: #FAFBF3 !important;
        border-radius: 16px !important;
    }

    div[data-testid="stFileUploader"] section {
        background-color: var(--sage-ivory);
        border: 1.5px dashed var(--sage-forest);
        border-radius: 16px;
        padding: 1.2rem;
    }

    div[data-testid="stExpander"] {
        background-color: var(--sage-ivory-soft);
        border: 1px solid var(--sage-border);
        border-radius: 14px;
    }

    .upload-card {
        background-color: var(--sage-ivory);
        border: 1px solid var(--sage-border);
        border-radius: 18px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(36, 48, 37, 0.04);
    }

    .upload-card h4 {
        font-family: 'Fraunces', Georgia, serif;
        font-size: 1.25rem;
        font-weight: 500;
        margin: 0 0 0.3rem 0;
        color: var(--sage-ink);
    }

    .upload-card p {
        font-size: 0.88rem;
        color: var(--sage-muted);
        margin: 0;
        line-height: 1.5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def request_api(
    method: str,
    path: str,
    base_url: str,
    payload: dict | None = None,
    files: dict | None = None,
    timeout: float = 30.0,
) -> tuple[dict | None, str | None]:
    url = f"{base_url.rstrip('/')}{path}"
    try:
        with httpx.Client(timeout=timeout) as client:
            response = client.request(method, url, json=payload, files=files)
            response.raise_for_status()
            return response.json(), None
    except httpx.ConnectError:
        return None, f"Cannot reach backend at {base_url}. Make sure the FastAPI server is running."
    except httpx.TimeoutException:
        return None, "Request timed out while waiting for the backend."
    except httpx.HTTPStatusError as exc:
        return None, f"Backend returned HTTP {exc.response.status_code}: {exc.response.text}"
    except Exception as exc:
        return None, f"Unexpected error: {exc}"


def init_session_state() -> None:
    if "api_url" not in st.session_state:
        st.session_state.api_url = DEFAULT_API_URL
    if "conversations" not in st.session_state:
        st.session_state.conversations = {
            "session-1": [{"role": "assistant", "content": WELCOME_MESSAGE}]
        }
    if "active_session" not in st.session_state:
        st.session_state.active_session = "session-1"
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None


def create_new_session() -> None:
    short_id = uuid.uuid4().hex[:6]
    new_id = f"session-{len(st.session_state.conversations) + 1}-{short_id}"
    st.session_state.conversations[new_id] = [
        {"role": "assistant", "content": WELCOME_MESSAGE}
    ]
    st.session_state.active_session = new_id


def submit_question(question: str, api_url: str, session_id: str) -> None:
    cleaned = question.strip()
    if not cleaned:
        return

    messages = st.session_state.conversations[session_id]
    messages.append({"role": "user", "content": cleaned})

    with st.chat_message("user"):
        st.markdown(cleaned)

    with st.chat_message("assistant"):
        with st.spinner("Looking through Northstar policies..."):
            data, error = request_api(
                "POST",
                "/ask",
                api_url,
                payload={"question": cleaned, "conversation_id": session_id},
                timeout=60.0,
            )
        if error:
            reply = f"Error: {error}"
            st.error(reply)
        else:
            reply = (data or {}).get("answer") or "No response returned."
            st.markdown(reply)

    messages.append({"role": "assistant", "content": reply})


def render_sidebar() -> tuple[str, bool, int]:
    with st.sidebar:
        st.markdown(
            '<div class="sidebar-brand">🌿 Northstar</div>'
            '<div class="sidebar-sub">Warm Workplace Policy Companion</div>',
            unsafe_allow_html=True,
        )

        health_data, health_error = request_api(
            "GET", "/health", st.session_state.api_url, timeout=3.0
        )
        is_online = health_error is None and (health_data or {}).get("status") == "ok"

        if is_online:
            st.markdown(
                '<span class="status-pill status-online">● Connected</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="status-pill status-offline">● Backend Offline</span>',
                unsafe_allow_html=True,
            )
            st.caption("Start with `uv run uvicorn northstar_assistant.api:app`.")
            if st.button("Retry Connection", use_container_width=True):
                st.rerun()

        st.divider()
        st.markdown("**Conversations**")

        session_ids = list(st.session_state.conversations.keys())
        current_index = session_ids.index(st.session_state.active_session)
        selected_session = st.selectbox(
            "Active Conversation",
            options=session_ids,
            index=current_index,
            label_visibility="collapsed",
        )
        st.session_state.active_session = selected_session

        col1, col2 = st.columns(2)
        with col1:
            if st.button("+ New Chat", type="primary", use_container_width=True):
                create_new_session()
                st.rerun()
        with col2:
            if st.button("Clear Chat", use_container_width=True):
                request_api(
                    "POST",
                    f"/conversations/{selected_session}/clear",
                    st.session_state.api_url,
                    timeout=5.0,
                )
                st.session_state.conversations[selected_session] = [
                    {"role": "assistant", "content": WELCOME_MESSAGE}
                ]
                st.rerun()

        policies = []
        if is_online:
            policy_data, _ = request_api(
                "GET", "/policies", st.session_state.api_url, timeout=5.0
            )
            policies = (policy_data or {}).get("policies", [])

        st.divider()
        with st.expander(f"Policy Library ({len(policies)})", expanded=False):
            if policies:
                for item in policies:
                    st.markdown(f"- **{item['title']}**  \n  `{item['filename']}`")
            elif is_online:
                st.caption("No policy documents indexed yet.")
            else:
                st.caption("Connect to the backend to view indexed policies.")

        with st.expander("Connection Settings", expanded=False):
            api_url = st.text_input("Backend API URL", value=st.session_state.api_url)
            st.session_state.api_url = api_url.strip() or DEFAULT_API_URL

    return st.session_state.api_url, is_online, len(policies)


def render_header(session_id: str, is_online: bool, policy_count: int) -> None:
    safe_session = html.escape(session_id)
    status_text = f"● {policy_count} Policies Ready" if is_online else "● Offline"
    st.markdown(
        f"""
        <div class="top-bar">
            <div class="top-brand-wrap">
                <div class="brand-mark">🌿</div>
                <div>
                    <h1 class="top-title">Northstar Policy Desk</h1>
                    <p class="top-subtitle">Thoughtful guidance on travel, leave, expenses, IT, and security</p>
                </div>
            </div>
            <div class="top-badges">
                <span class="badge-ivory">{safe_session}</span>
                <span class="badge-sage">{status_text}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chat_tab(api_url: str, is_online: bool) -> None:
    session_id = st.session_state.active_session
    messages = st.session_state.conversations[session_id]
    has_user_turns = any(m["role"] == "user" for m in messages)

    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if not has_user_turns:
        st.markdown(
            """
            <div class="welcome-banner">
                <h2 class="welcome-heading">How can I help you today?</h2>
                <p class="welcome-copy">
                    Pick a common question below or type your own — I can explain policy rules
                    and calculate allowances, deadlines, or prorated leave directly in chat.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        cols = st.columns(2)
        for idx, (category, question) in enumerate(SUGGESTED_QUESTIONS):
            with cols[idx % 2]:
                if st.button(
                    f"**{category}**\n\n{question}",
                    key=f"sample_{idx}",
                    use_container_width=True,
                ):
                    st.session_state.pending_question = question
                    st.rerun()

    pending = st.session_state.pending_question
    if pending:
        st.session_state.pending_question = None
        submit_question(pending, api_url, session_id)

    prompt = st.chat_input(
        "Write a question about Northstar policies...",
        disabled=not is_online,
    )
    if prompt:
        submit_question(prompt, api_url, session_id)


def render_upload_tab(api_url: str, is_online: bool) -> None:
    st.markdown(
        """
        <div class="upload-card">
            <h4>Add a Policy Document</h4>
            <p>
                Upload a Markdown (<code>.md</code>) or plain-text (<code>.txt</code>) policy file.
                It will be saved to your knowledge base and appended to the vector store without
                affecting existing documents.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Drop or browse a policy file",
        type=["md", "txt"],
        help="Supported formats: Markdown (.md) and plain text (.txt).",
    )

    if uploaded_file is not None:
        raw_bytes = uploaded_file.getvalue()
        try:
            preview_text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            st.error("The selected file is not valid UTF-8 text.")
            return

        with st.expander(f"Preview · {uploaded_file.name}", expanded=False):
            st.text(preview_text[:3000])

        if st.button(
            "Upload & Append to Knowledge Base",
            type="primary",
            use_container_width=True,
            disabled=not is_online,
        ):
            with st.spinner("Chunking, embedding, and appending policy..."):
                data, error = request_api(
                    "POST",
                    "/policies/upload",
                    api_url,
                    files={"file": (uploaded_file.name, raw_bytes, "text/plain")},
                    timeout=60.0,
                )
            if error:
                st.error(error)
            else:
                result = data or {}
                st.success(
                    f"Appended **{result.get('title', uploaded_file.name)}** "
                    f"(`{result.get('filename', uploaded_file.name)}`) — "
                    f"{result.get('chunks_added', 0)} chunks indexed."
                )


def main() -> None:
    init_session_state()
    api_url, is_online, policy_count = render_sidebar()
    render_header(st.session_state.active_session, is_online, policy_count)

    chat_tab, upload_tab = st.tabs(["Policy Chat", "Upload Policy"])

    with chat_tab:
        render_chat_tab(api_url, is_online)

    with upload_tab:
        render_upload_tab(api_url, is_online)


if __name__ == "__main__":
    main()
