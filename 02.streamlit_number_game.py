import random
import streamlit as st

st.title("숫자 맞히기 게임")
st.write("1부터 100 사이의 숫자를 맞추어 보세요!")

# initialize session state
if "number" not in st.session_state or st.button("새 게임 시작"):
    st.session_state.number = random.randint(1, 100)
    st.session_state.attempts = 0
    st.session_state.message = ""

# input field
guess_input = st.text_input("숫자를 입력하세요:")

if st.button("제출"):
    guess_str = guess_input.strip()
    if not guess_str.isdigit():
        st.session_state.message = "유효한 숫자를 입력하세요."
    else:
        guess = int(guess_str)
        st.session_state.attempts += 1
        if guess < 1 or guess > 100:
            st.session_state.message = "숫자는 1에서 100 사이여야 합니다."
        elif guess == st.session_state.number:
            st.session_state.message = f"정답! {st.session_state.attempts}번 만에 맞추셨습니다."
        elif guess < st.session_state.number:
            st.session_state.message = "더 큽니다."
        else:
            st.session_state.message = "더 작습니다."

# display feedback
if st.session_state.message:
    st.write(st.session_state.message)

# show attempts if any
if st.session_state.attempts > 0 and "정답" not in st.session_state.message:
    st.write(f"현재까지 시도: {st.session_state.attempts}")
