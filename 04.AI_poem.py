
import openai
from dotenv import load_dotenv
import os

load_dotenv()

openai.azure_endpoint = os.getenv("ENDPOINT")
openai.api_key = os.getenv("API_KEY")
openai.api_type = os.getenv("API_TYPE")
openai.api_version = os.getenv("API_VERSION")


import os
import streamlit as st
from dotenv import load_dotenv
import openai
import random

load_dotenv()

# configure OpenAI if env vars present (best-effort)
if os.getenv("API_KEY"):
    try:
        openai.api_key = os.getenv("API_KEY")
    except Exception:
        pass

st.set_page_config(page_title="AI 시 챗봇", page_icon="📝")
st.title("AI 시 챗봇")
st.write("주제를 입력하면 AI가 짧은 시를 생성합니다. (OpenAI 설정이 없으면 간단한 로컬 생성기를 사용합니다.)")

if "messages" not in st.session_state:
    st.session_state.messages = []

def generate_poem(subject: str, content: str) -> str:
    prompt = f"You are an AI poet. Write a short poem about '{subject}' with details: {content}. Keep it concise and poetic."
    # Try Azure-style call first (original script used azure-style)
    try:
        if hasattr(openai, "chat") and hasattr(openai.chat, "completions"):
            resp = openai.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4.1"),
                temperature=0.7,
                messages=[{"role": "system", "content": "You are an AI poet."},
                          {"role": "user", "content": prompt}]
            )
            return resp.choices[0].message.content
    except Exception:
        pass

    # Try standard OpenAI ChatCompletion
    try:
        resp = openai.ChatCompletion.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4"),
            temperature=0.7,
            messages=[{"role": "system", "content": "You are an AI poet."},
                      {"role": "user", "content": prompt}]
        )
        # different client versions store text differently
        if resp.choices and hasattr(resp.choices[0], "message"):
            return resp.choices[0].message.get("content", "")
        return resp.choices[0].text
    except Exception:
        pass

    # Fallback local generator
    lines = [
        f"{subject}의 향기, {content} 속에",
        f"바람은 속삭이고, 기억은 머물러",
        f"밤은 잔잔히 별을 떠올리며",
        f"우리의 말은 조용히 시가 된다."
    ]
    # shuffle a bit to vary
    random.shuffle(lines)
    return "\n".join(lines)

with st.form("poem_form"):
    subject = st.text_input("주제", "사랑")
    content = st.text_area("내용(선택 사항)", "따뜻한 기억")
    submitted = st.form_submit_button("보내기")

if submitted:
    user_text = f"주제: {subject}\n내용: {content}"
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.spinner("AI가 시를 짓는 중..."):
        poem = generate_poem(subject, content)
    st.session_state.messages.append({"role": "assistant", "content": poem})

st.markdown("---")
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.info(msg["content"])  # user messages shown as info
    else:
        st.success(msg["content"])  # assistant messages shown as success

if st.button("새 대화 시작"):
    st.session_state.messages = []