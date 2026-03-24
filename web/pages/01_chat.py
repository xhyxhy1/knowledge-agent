"""Chat page – RAG-powered multi-turn conversation."""
import uuid
import streamlit as st

st.set_page_config(page_title="Chat", page_icon="💬", layout="wide")
st.title("💬 Chat with your Knowledge Base")

# Session state init
if "conv_id" not in st.session_state:
    st.session_state.conv_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "history" not in st.session_state:
    st.session_state.history = []  # Claude API format

# Sidebar controls
with st.sidebar:
    st.header("Session")
    if st.button("New conversation"):
        st.session_state.conv_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.history = []
        st.rerun()
    st.caption(f"ID: `{st.session_state.conv_id[:8]}…`")

# Display history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("tools"):
            with st.expander("Tools used"):
                for t in msg["tools"]:
                    st.json(t)

# Input
if prompt := st.chat_input("Ask a question…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                from agent.orchestrator import run_agent
                result = run_agent(
                    user_message=prompt,
                    conversation_id=st.session_state.conv_id,
                    history=st.session_state.history,
                )
                answer = result["answer"]
                tools_used = result["tool_calls_made"]

                st.markdown(answer)
                if tools_used:
                    with st.expander(f"Tools used ({len(tools_used)})"):
                        for t in tools_used:
                            st.json(t)

                # Update session history (keep last 10 turns)
                st.session_state.history.append({"role": "user", "content": prompt})
                st.session_state.history.append({"role": "assistant", "content": answer})
                st.session_state.history = st.session_state.history[-20:]

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "tools": tools_used,
                })
            except Exception as e:
                st.error(f"Error: {e}")
