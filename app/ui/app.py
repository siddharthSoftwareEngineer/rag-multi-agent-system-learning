import streamlit as st
import requests
import uuid

st.title("Agentic Chatbot")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "chat" not in st.session_state:
    st.session_state.chat = []

user_input = st.chat_input("Ask something...")

if user_input:
    st.session_state.chat.append(("user", user_input))
    res = requests.post(
        "http://localhost:8000/api/v1/chat",
        json={
            "session_id": st.session_state.session_id,
            "message": user_input
        }
    )

    data = res.json()
    print(data)
    if "response" in data:
        reply = data["response"]
    else:
        reply = f"Error: {data}"

    st.session_state.chat.append(("assistant", reply))

for role, msg in st.session_state.chat:
    with st.chat_message(role):
        st.write(msg)