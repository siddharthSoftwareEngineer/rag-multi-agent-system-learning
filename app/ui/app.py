import streamlit as st
import requests
import uuid
from datetime import datetime
import time
import json

API_BASE = "http://localhost:8001/api/v1"

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Agentic Chat",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }

[data-testid="stSidebar"] {
    background: #0f0f11 !important;
    border-right: 1px solid #1e1e24 !important;
    padding-top: 0 !important;
}
[data-testid="stSidebar"] > div:first-child { padding: 0; }

.sidebar-header {
    display: flex; align-items: center; gap: 10px;
    padding: 20px 18px 14px; border-bottom: 1px solid #1e1e24;
}
.sidebar-logo {
    font-size: 20px;
    background: linear-gradient(135deg, #34d399, green);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    font-weight: 600; letter-spacing: -0.5px;
}
.sidebar-subtitle {
    font-size: 11px; color: #4a4a6a; letter-spacing: 0.08em;
    text-transform: uppercase; font-family: 'DM Mono', monospace;
}

.history-section-label {
    font-size: 10px; color: #34d399; letter-spacing: 0.12em;
    text-transform: uppercase; font-family: 'DM Mono', monospace;
    padding: 4px 18px 6px;
}

.session-item {
    padding: 9px 18px; cursor: pointer;
    border-left: 2px solid transparent;
    transition: all 0.15s; display: flex; align-items: flex-start; gap: 10px;
}
.session-item:hover { background: #141418; border-left-color: #3e3e52; }
.session-item.active { background: #16161f; border-left-color: green; }
.session-icon { font-size: 14px; margin-top: 1px; flex-shrink: 0; }
.session-info { overflow: hidden; flex: 1; }
.session-title {
    font-size: 13px; color: #c8c8dc; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis; font-weight: 400; line-height: 1.3;
}
.session-meta {
    font-size: 10px; color: white;
    font-family: 'DM Mono', monospace; margin-top: 2px;
}
.session-item.active .session-title { color: green; }

.chat-topbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 16px 28px; border-bottom: 1px solid #14141a; flex-shrink: 0;
}
.chat-topbar-title { font-size: 14px; font-weight: 500; color: #7070a0; font-family: 'DM Mono', monospace; }
.session-badge {
    font-size: 10px; font-family: 'DM Mono', monospace; color: white;
    background: #111116; border: 1px solid #1e1e28;
    padding: 3px 8px; border-radius: 4px; letter-spacing: 0.04em;
}
.main-container {
    display: flex;
    flex-direction: column;
    height: 100vh;
}

.messages-container {
    overflow-y: auto; padding: 32px 28px 20px;
    display: flex; flex-direction: column; gap: 24px;
}
.message-row { display: flex; gap: 14px; 
animation: fadeSlideIn 0.3s ease; }
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
.message-row.user { align-self: flex-end; flex-direction: row-reverse; }
.message-row.assistant { align-self: flex-start; }
.avatar {
    width: 32px; height: 32px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 14px; flex-shrink: 0; margin-top: 2px;
}
.avatar.user { background: linear-gradient(135deg, green, green); }
.avatar.assistant { background: #1a1a24; border: 1px solid #26263a; }
.bubble-wrap { display: flex; flex-direction: column; gap: 4px; }
.message-row.user .bubble-wrap { align-items: flex-end; }
.bubble {
    padding: 12px 16px; border-radius: 12px; font-size: 14px;
    line-height: 1.65; max-width: 600px; word-break: break-word;
}
.bubble.user {
    background: linear-gradient(135deg, #4f46e5, green);
    color: #f0eeff; border-bottom-right-radius: 4px;
}
.bubble.assistant {
    background: #14141c; border: 1px solid #1e1e2c;
    color: #c8c8dc; border-bottom-left-radius: 4px;
}
.bubble-time { font-size: 10px; color: #2e2e42; font-family: 'DM Mono', monospace; padding: 0 4px; }

/* Loader animation */
.loader {
    display: inline-flex;
    gap: 4px;
    align-items: center;
}
.loader-dot {
    width: 6px;
    height: 6px;
    background: #34d399;
    border-radius: 50%;
    animation: bounce 1.4s infinite ease-in-out both;
}
.loader-dot:nth-child(1) { animation-delay: -0.32s; }
.loader-dot:nth-child(2) { animation-delay: -0.16s; }
@keyframes bounce {
    0%, 80%, 100% { transform: scale(0); opacity: 0.3; }
    40% { transform: scale(1); opacity: 1; }
}

.empty-state {
    flex: 1; display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 16px;
    color: #2a2a38; text-align: center; padding: 40px;
}
.empty-icon { font-size: 48px; margin-bottom: 8px; opacity: 0.4; }
.empty-title { font-size: 20px; font-weight: 500; color: #c8c8dc; letter-spacing: -0.3px; }
.empty-sub { font-size: 13px; color: #5a5a7a; max-width: 320px; line-height: 1.6; }

.api-error {
    margin: 8px 18px; padding: 8px 12px;
    background: #1a0f0f; border: 1px solid #4a1a1a;
    border-radius: 6px; font-size: 11px; color: #e07070;
    font-family: 'DM Mono', monospace;
}

[data-testid="stChatInput"] {
    border: 1px solid #1e1e2e !important; border-radius: 12px !important;
    background: #111118 !important;
}
[data-testid="stChatInput"] textarea {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 14px !important; color: #c8c8dc !important; background: transparent !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: #4f46e5 !important; box-shadow: 0 0 0 3px #4f46e51a !important;
}

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #1e1e2e; border-radius: 4px; }

.thinking-bubble {
    background: #0d0d14 !important;
    border: 1px dashed #26263a !important;
    color: #7070a0 !important;
    font-size: 12px !important;
    padding: 8px 12px !important;
    display: flex;
    align-items: center;
    gap: 8px;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_session_history(session_id: str) -> list:
    """
    GET /api/v1/session-chat-history/{session_id}
    API returns a bare list of {type, content} dicts, e.g.:
        [{"type": "HumanMessage", "content": "Hello"}, ...]
    """
    try:
        res = requests.get(f"{API_BASE}/session-chat-history/{session_id}", timeout=5)
        if res.ok:
            raw = res.json()
            # Handle both bare list and {"messages": [...]} envelope
            if isinstance(raw, dict):
                raw = raw.get("messages", [])
            if not isinstance(raw, list):
                return []
            messages = []
            for m in raw:
                role = "user" if m.get("type") == "HumanMessage" else "assistant"
                content = m.get("content", "").strip()
                if content:                      # skip empty entries
                    messages.append({
                        "role": role,
                        "content": content,
                        "time": "",
                    })
            return messages
    except Exception:
        pass
    return []


def _title_from_messages(messages: list) -> str:
    """Pick a display title: first human message, truncated to 42 chars."""
    for m in messages:
        if m.get("role") == "user" and m.get("content", "").strip():
            text = m["content"].strip()
            return text[:42] + ("…" if len(text) > 42 else "")
    return "New conversation"


def fetch_all_sessions_from_api() -> dict:
    """
    GET /api/v1/chat-history → plain list of session-id strings, e.g.
        ["05327474-...", "5982fa53-...", ...]

    Each session is registered with loaded=False so messages are fetched
    lazily only when the user clicks into that session.
    """
    try:
        res = requests.get(f"{API_BASE}/chat-history", timeout=5)
        if res.ok:
            session_ids = res.json()          # plain list of UUID strings
            sessions = {}
            for sid in session_ids:
                if not isinstance(sid, str):  # guard against unexpected shapes
                    continue
                sessions[sid] = {
                    "title": sid[:8] + "…",   # placeholder until messages load
                    "messages": [],
                    "message_count": 0,
                    "created_at": datetime.now(),
                    "loaded": False,
                }
            return sessions
    except Exception:
        pass
    return {}


# ── Session state init ────────────────────────────────────────────────────────

def init_state():
    params = st.query_params
    url_session = params.get("session", None)

    # ── Bootstrap: pull all sessions from API on first load ──
    if "all_sessions" not in st.session_state:
        st.session_state.all_sessions = fetch_all_sessions_from_api()
        st.session_state.api_ok = bool(st.session_state.all_sessions) or True
        st.session_state.pending_response = False  # Track if we're waiting for API

    if "active_session_id" not in st.session_state:
        if url_session and url_session in st.session_state.all_sessions:
            st.session_state.active_session_id = url_session
        else:
            # create a fresh local session (will be persisted once user sends a message)
            new_id = url_session or str(uuid.uuid4())
            st.session_state.active_session_id = new_id
            st.session_state.all_sessions[new_id] = {
                "title": "New conversation",
                "messages": [],
                "message_count": 0,
                "created_at": datetime.now(),
                "loaded": True,
            }
            st.query_params["session"] = new_id

    # ── Lazy-load messages for the active session if not yet fetched ──
    _load_session(st.session_state.active_session_id)


def get_active():
    return st.session_state.all_sessions[st.session_state.active_session_id]


def _load_session(sid: str):
    """Fetch messages for a session and update title if still a placeholder."""
    session = st.session_state.all_sessions.get(sid, {})
    if not session.get("loaded", False):
        msgs = fetch_session_history(sid)
        session["messages"] = msgs
        session["message_count"] = len(msgs)
        session["loaded"] = True
        # Derive a real title from the first human message
        if session["title"].endswith("…") and len(session["title"]) <= 9:
            session["title"] = _title_from_messages(msgs)


def switch_session(sid: str):
    st.session_state.active_session_id = sid
    st.query_params["session"] = sid
    _load_session(sid)


def new_session():
    sid = str(uuid.uuid4())
    st.session_state.all_sessions[sid] = {
        "title": "New conversation",
        "messages": [],
        "message_count": 0,
        "created_at": datetime.now(),
        "loaded": True,
    }
    switch_session(sid)


init_state()


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-header">
        <div>
            <div class="sidebar-logo">✦ Agentic</div>
            <div class="sidebar-subtitle">Chat Interface</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([3, 1])
    with col1:
        if st.button("＋  New conversation", key="new_chat", use_container_width=True):
            new_session()
            st.rerun()
    with col2:
        # Refresh history from API
        if st.button("↻", key="refresh_history", use_container_width=True, help="Refresh sessions from server"):
            st.session_state.all_sessions = fetch_all_sessions_from_api()
            # re-add current local session if it got wiped
            sid = st.session_state.active_session_id
            if sid not in st.session_state.all_sessions:
                st.session_state.all_sessions[sid] = {
                    "title": "New conversation",
                    "messages": [],
                    "message_count": 0,
                    "created_at": datetime.now(),
                    "loaded": True,
                }
            st.rerun()

    st.markdown('<div class="history-section-label">Recent</div>', unsafe_allow_html=True)

    sorted_sessions = sorted(
        st.session_state.all_sessions.items(),
        key=lambda x: x[1].get("created_at", datetime.min),
        reverse=True,
    )

    for sid, sdata in sorted_sessions:
        is_active = sid == st.session_state.active_session_id
        active_cls = "active" if is_active else ""
        msg_count = sdata.get("message_count") or len(sdata.get("messages", []))
        time_str = sdata["created_at"].strftime("%b %d, %H:%M")

        st.markdown(f"""
        <div class="session-item {active_cls}">
            <div class="session-icon">{'💬' if is_active else '○'}</div>
            <div class="session-info">
                <div class="session-title">{sdata['title']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Open", key=f"open_{sid}", use_container_width=True):
            switch_session(sid)
            st.rerun()

    st.markdown("""
    <div style="padding:20px 18px 0;border-top:1px solid #1a1a22;margin-top:12px;">
        <div style="font-size:10px;color:white;font-family:'DM Mono',monospace;line-height:1.8;">
            History synced from server<br>Share URL to resume session
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── Main area ─────────────────────────────────────────────────────────────────
active = get_active()
sid = st.session_state.active_session_id

st.markdown(f"""
<div class="chat-topbar">
    <div class="chat-topbar-title">{active['title']}</div>
    <div class="session-badge">{sid[:8]}…</div>
</div>
""", unsafe_allow_html=True)

# Display messages container
st.markdown('<div class="messages-container">', unsafe_allow_html=True)

if not active["messages"]:
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">✦</div>
        <div class="empty-title">Start a conversation</div>
        <div class="empty-sub">Ask anything. Your session is saved in the URL — bookmark or share to resume.</div>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in active["messages"]:
        role = msg["role"]
        content = msg["content"]
        ts = msg.get("time", "")
        avatar = "👤" if role == "user" else "✦"

        st.markdown(f"""
        <div class="message-row {role}">
            <div class="avatar {role}">{avatar}</div>
            <div class="bubble-wrap">
                <div class="bubble {role}">{content}</div>
                <div class="bubble-time">{ts}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Initial loader placeholder
    initial_loader_placeholder = st.empty()
    if st.session_state.get("pending_response", False):
        initial_loader_placeholder.markdown("""
        <div class="message-row assistant">
            <div class="avatar assistant">✦</div>
            <div class="bubble-wrap">
                <div class="bubble assistant">
                    <div class="loader">
                        <div class="loader-dot"></div>
                        <div class="loader-dot"></div>
                        <div class="loader-dot"></div>
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ── Chat input ────────────────────────────────────────────────────────────────
user_input = st.chat_input("Message…", disabled=st.session_state.get("pending_response", False))

# Process the message if there's input and not already waiting for response
if user_input and not st.session_state.get("pending_response", False):
    now = datetime.now().strftime("%H:%M")
    
    # Add user message immediately
    active["messages"].append({"role": "user", "content": user_input, "time": now})
    
    if active["title"] == "New conversation":
        active["title"] = user_input[:42] + ("…" if len(user_input) > 42 else "")
    
    # Set pending response flag to show loader
    st.session_state.pending_response = True
    
    # Store the user input to process after rerun
    st.session_state.user_input_to_process = user_input
    
    # Rerun to show the user message and loader immediately
    st.rerun()

# Process the API call after showing the UI
if st.session_state.get("pending_response", False) and st.session_state.get("user_input_to_process"):
    user_msg = st.session_state.user_input_to_process
    
    thinking_placeholder = st.empty()
    assistant_placeholder = st.empty()
    full_reply = ""
    
    try:
        with requests.post(
            f"{API_BASE}/chat",
            json={"session_id": sid, "message": user_msg},
            stream=True,
            timeout=180,
        ) as res:
            if res.status_code == 200:
                for line in res.iter_lines():
                    if line:
                        decoded = line.decode('utf-8')
                        if decoded.startswith("data: "):
                            data = json.loads(decoded[6:])
                            if data["type"] == "thinking":
                                initial_loader_placeholder.empty()
                                thinking_placeholder.markdown(f"""
                                <div class="message-row assistant">
                                    <div class="avatar assistant">✦</div>
                                    <div class="bubble-wrap">
                                        <div class="bubble assistant thinking-bubble">
                                            <span>Thinking: </span> {data['content']}
                                        </div>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                            elif data["type"] == "content":
                                initial_loader_placeholder.empty() # Clear initial dots
                                if not full_reply:
                                    thinking_placeholder.empty() # Clear thinking when content starts
                                full_reply += data["content"]
                                assistant_placeholder.markdown(f"""
                                <div class="message-row assistant">
                                    <div class="avatar assistant">✦</div>
                                    <div class="bubble-wrap">
                                        <div class="bubble assistant">{full_reply}</div>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
            else:
                full_reply = f"Error: {res.status_code}"
    except Exception as e:
        full_reply = f"Error: {e}"

    if full_reply:
        if sid in st.session_state.all_sessions:
            # Check if message already exists to avoid duplicates
            existing_msgs = st.session_state.all_sessions[sid]["messages"]
            if not existing_msgs or existing_msgs[-1].get("content") != full_reply:
                st.session_state.all_sessions[sid]["messages"].append({
                    "role": "assistant",
                    "content": full_reply,
                    "time": datetime.now().strftime("%H:%M"),
                })
            
            st.session_state.all_sessions[sid]["message_count"] = len(st.session_state.all_sessions[sid]["messages"])
            # Set to false to trigger a fresh sync from API on rerun
            st.session_state.all_sessions[sid]["loaded"] = False 

    # Small delay to ensure backend file I/O (memory.json) is complete
    time.sleep(0.5)
    
    # Clear pending state
    st.session_state.pending_response = False
    st.session_state.user_input_to_process = None
    
    # Rerun to show the final response
    st.rerun()