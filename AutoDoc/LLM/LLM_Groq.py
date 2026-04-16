# streamlit_groq_stream.py
import os
import threading
import queue
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Groq Streaming Chat", layout="wide")
st.title("Groq Streaming Chat (streaming tokens)")

# -------------------------
# Sidebar settings & API key
# -------------------------
st.sidebar.header("Settings")
api_key = st.sidebar.text_input("GROQ API Key (or set GROQ_API_KEY env)", type="password")
model = st.sidebar.text_input("Model", value="llama-3.3-70b-versatile")
temperature = st.sidebar.slider("Temperature", 0.0, 2.0, 1.0, 0.01)
max_tokens = st.sidebar.number_input("Max completion tokens", min_value=16, max_value=8192, value=1024, step=16)
top_p = st.sidebar.slider("top_p", 0.0, 1.0, 1.0, 0.01)

if api_key:
    os.environ["GROQ_API_KEY"] = api_key

# Basic API key check
if "GROQ_API_KEY" not in os.environ or not os.environ.get("GROQ_API_KEY"):
    st.warning("Please provide a GROQ API key in the sidebar or set the GROQ_API_KEY environment variable.")
    st.stop()

# -------------------------
# session state for history
# -------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of dicts: {"role": "user"/"assistant", "content": "..."}
if "streaming" not in st.session_state:
    st.session_state.streaming = False

# -------------------------
# UI: conversation & input
# -------------------------
chat_col, control_col = st.columns([3, 1])

with chat_col:
    st.subheader("Conversation")
    history_box = st.empty()
    def render_history():
        for msg in st.session_state.history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                st.markdown(f"**You:** {content}")
            else:
                st.markdown(f"**Assistant:** {content}")
    render_history()

with control_col:
    st.subheader("New message")
    user_input = st.text_area("Type your message", value="will norris lose WDC", height=100)
    add_context = st.checkbox("Include previous assistant example as extra context", value=False)
    send_btn = st.button("Send (stream)")

# area for streaming assistant content
stream_output = st.empty()
status = st.empty()

# queue to receive tokens from background thread
token_q = queue.Queue()

def groq_stream_worker(messages, model_name, temperature, max_tokens, top_p, q):
    """
    Background worker: calls Groq streaming API and pushes token pieces into q.
    On completion it puts a None sentinel to indicate finished.
    """
    try:
        client = Groq()  # uses env var GROQ_API_KEY
        comp = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_completion_tokens=max_tokens,
            top_p=top_p,
            stream=True,
        )

        # Collect streaming content
        for chunk in comp:
            # Many SDKs return an object; we try to access chunk.choices[0].delta.content
            try:
                delta = chunk.choices[0].delta
                content_piece = getattr(delta, "content", "") or ""
            except Exception:
                # Fallback: try dictionary-like access
                try:
                    content_piece = chunk["choices"][0]["delta"].get("content", "") or ""
                except Exception:
                    content_piece = ""
            if content_piece:
                q.put(content_piece)
        # signal done
        q.put(None)
    except Exception as e:
        # send error sentinel as tuple to the queue
        q.put(("__ERROR__", str(e)))

def start_stream(messages):
    # mark streaming
    st.session_state.streaming = True
    # clear last assistant placeholder
    stream_output.empty()
    status.info("Starting stream...")
    # start background thread
    t = threading.Thread(
        target=groq_stream_worker,
        args=(messages, model, temperature, max_tokens, top_p, token_q),
        daemon=True,
    )
    t.start()

# If send button pressed -> prepare messages & start streaming
if send_btn:
    # build messages list similar to your original code
    messages = [
        {"role": "user", "content": "will norris lose WDC"},
        {
            "role": "assistant",
            "content": (
                "You're referring to Lando Norris, the British Formula One driver. As of my knowledge cutoff, "
                "I don't have real-time information about the current Formula One season. However, I can provide "
                "some general context.\n\nLando Norris has been a strong contender in the Formula One World Drivers' Championship (WDC) "
                "in recent seasons, driving for the McLaren team. While he has shown impressive speed and consistency, "
                "the competition in F1 is incredibly fierce, with top drivers like Max Verstappen, Charles Leclerc, and Lewis Hamilton "
                "often vying for the top spots.\n\nIt's difficult to predict with certainty whether Lando Norris will lose the WDC or not, "
                "as it depends on various factors such as his performance, the performance of his team, and the overall competitiveness of the field. "
                "However, I can suggest some possible scenarios that could affect his chances:\n\n1. Consistency\n2. Team performance\n3. Rivals' performance\n4. Luck and circumstances\n\n"
                "To get a better sense of Lando Norris's current chances, I recommend checking the latest F1 news, standings, and analysis from reputable sources."
            ),
        },
        {"role": "user", "content": user_input},
    ]

    if not user_input.strip():
        st.warning("Please type a message before sending.")
    else:
        # add the user's message to history immediately
        st.session_state.history.append({"role": "user", "content": user_input})
        # push a placeholder assistant message while streaming
        st.session_state.history.append({"role": "assistant", "content": ""})
        # rerender history quickly
        history_box.empty()
        render_history()
        # start streaming
        start_stream(messages)

# If currently streaming, consume queue and update UI
if st.session_state.streaming:
    assembled = ""
    # find the last assistant item in history and update it as tokens arrive
    last_assistant_index = None
    for i in range(len(st.session_state.history) - 1, -1, -1):
        if st.session_state.history[i]["role"] == "assistant":
            last_assistant_index = i
            break

    if last_assistant_index is None:
        # safety
        st.session_state.history.append({"role": "assistant", "content": ""})
        last_assistant_index = len(st.session_state.history) - 1

    try:
        while True:
            try:
                item = token_q.get(timeout=0.25)
            except queue.Empty:
                # Update UI with whatever we have so far
                history_box.empty()
                render_history()
                # continue loop to wait for more tokens or finish
                # but break if background thread finished (we'll detect via queue or handle)
                break

            if item is None:
                # finished successfully
                status.success("Streaming complete.")
                st.session_state.streaming = False
                break
            if isinstance(item, tuple) and item[0] == "__ERROR__":
                # error from worker
                err_msg = item[1]
                status.error(f"Streaming error: {err_msg}")
                st.session_state.streaming = False
                break

            # normal token piece
            assembled += item
            # update session state assistant content
            st.session_state.history[last_assistant_index]["content"] = assembled
            # re-render conversation
            history_box.empty()
            render_history()
    except Exception as e:
        status.error(f"Unexpected UI error: {e}")
        st.session_state.streaming = False

# Footer
st.markdown("---")
st.caption("Notes: Make sure your GROQ_API_KEY has permissions for the requested model. "
           "If streaming doesn't start, ensure the model name is valid and your network allows outbound requests to Groq's API.")
