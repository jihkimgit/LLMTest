from langchain_community.vectorstores import Chroma
from langchain_openai import AzureOpenAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_MODEL_NAME = 'text-embedding-3-large'
persist_directory = './chroma_db'
  
embedding_model = AzureOpenAIEmbeddings(
                        azure_deployment=EMBEDDING_MODEL_NAME, 
                        chunk_size=1000)

# 저장된 데이터베이스 불러오기
db = Chroma(
    persist_directory=persist_directory,
    embedding_function=embedding_model
)

from langchain_classic.chains import RetrievalQA 
from re import search  
from langchain_openai import AzureChatOpenAI  

MODEL_DEPLOYMENT_NAME = "gpt-4.1"

llm = AzureChatOpenAI(
        deployment_name=MODEL_DEPLOYMENT_NAME,                        
        temperature=1,                        
)

qa = RetrievalQA.from_chain_type(
         llm=llm,
         chain_type='stuff',
         retriever=db.as_retriever(
                 search_type='mmr',
                 search_kwargs={'k': 3,'fetch_k': 10}             ),
         return_source_documents=True         
         )

query = '실내 온도 조절 장치의 전기 공급은?' 
result = qa.invoke(query)
print("Answer:", result['result'])

import streamlit as st
from langchain_community.vectorstores import Chroma
from langchain_openai import AzureOpenAIEmbeddings, AzureChatOpenAI
from langchain_classic.chains import RetrievalQA
from dotenv import load_dotenv
import os

load_dotenv()

# 페이지 설정
st.set_page_config(page_title="벡터 검색 챗봇", layout="wide", initial_sidebar_state="expanded")
st.title("📚 벡터 검색 챗봇")
st.write("Tesla 소유자 매뉴얼에서 정보를 검색하여 답변합니다.")

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
if "qa_chain" not in st.session_state:
    st.session_state.qa_chain = None

# 초기화 함수
@st.cache_resource
def initialize_qa_chain():
    try:
        # Embedding 모델 설정
        EMBEDDING_MODEL_NAME = 'text-embedding-3-large'
        persist_directory = './chroma_db'
        
        embedding_model = AzureOpenAIEmbeddings(
            azure_deployment=EMBEDDING_MODEL_NAME,
            chunk_size=1000
        )
        
        # 저장된 데이터베이스 불러오기
        db = Chroma(
            persist_directory=persist_directory,
            embedding_function=embedding_model
        )
        
        # LLM 설정
        MODEL_DEPLOYMENT_NAME = "gpt-4.1"
        llm = AzureChatOpenAI(
            deployment_name=MODEL_DEPLOYMENT_NAME,
            temperature=1,
        )
        
        # QA Chain 설정
        qa = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type='stuff',
            retriever=db.as_retriever(
                search_type='mmr',
                search_kwargs={'k': 3, 'fetch_k': 10}
            ),
            return_source_documents=True
        )
        
        return qa
    except Exception as e:
        st.error(f"초기화 오류: {str(e)}")
        return None

# QA Chain 초기화
if st.session_state.qa_chain is None:
    with st.spinner("🔄 시스템 초기화 중..."):
        st.session_state.qa_chain = initialize_qa_chain()

# 사이드바 설정
with st.sidebar:
    st.header("⚙️ 설정")
    if st.button("🗑️ 대화 초기화"):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    st.subheader("💡 예시 질문")
    example_questions = [
        "실내 온도 조절 장치의 전기 공급은?",
        "Tesla의 배터리 성능은?",
        "유지보수 일정은 어떻게 됩니까?"
    ]
    
    for i, question in enumerate(example_questions, 1):
        if st.button(f"{i}. {question}", key=f"example_{i}"):
            st.session_state.messages.append({"role": "user", "content": question})
            st.rerun()

# 메시지 표시
st.subheader("💬 대화")
col1, col2 = st.columns([1, 1])

message_container = st.container(height=400, border=True)

with message_container:
    for message in st.session_state.messages:
        if message["role"] == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(message["content"])
        else:
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(message["content"])
                
                # 소스 문서 표시
                if "source_documents" in message:
                    with st.expander("📖 참고 자료"):
                        for doc in message["source_documents"]:
                            st.write(f"**출처:** {doc.metadata.get('source', 'Unknown')}")
                            st.write(f"**페이지:** {doc.metadata.get('page', 'N/A')}")
                            st.write(doc.page_content[:500] + "...")
                            st.divider()

# 입력 영역
st.divider()
user_input = st.chat_input("질문을 입력하세요...")

if user_input and st.session_state.qa_chain:
    # 사용자 메시지 추가
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.spinner("🔍 답변 생성 중..."):
        try:
            result = st.session_state.qa_chain.invoke(user_input)
            response = result['result']
            
            # AI 메시지 저장
            message_data = {
                "role": "assistant",
                "content": response,
                "source_documents": result.get('source_documents', [])
            }
            st.session_state.messages.append(message_data)
            st.rerun()
            
        except Exception as e:
            st.error(f"오류 발생: {str(e)}")
            st.session_state.messages.pop()  # 사용자 메시지 제거

elif user_input and not st.session_state.qa_chain:
    st.error("⚠️ 시스템이 아직 준비되지 않았습니다. 다시 시도해주세요.")

