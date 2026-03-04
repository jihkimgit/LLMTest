from langchain_openai import AzureChatOpenAI  
from dotenv import load_dotenv
import os
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage 

load_dotenv()

MODEL_DEPLOYMENT_NAME = "gpt-4.1"

llm = AzureChatOpenAI(
        deployment_name=MODEL_DEPLOYMENT_NAME,                        
        temperature=1,                        
)  

messages = [
         SystemMessage(content='당신은 업무 계획을 세워주는 업무 플래너 머신입니다. 사용자의 업무를 입력 받으면 이를 위한 계획을 작성합니다.'),     
         HumanMessage(content='신입사원 교육을 해야됩니다.') 
]  

# answer = llm.invoke(messages) 
# print(answer.content)

from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader('/workspaces/LLMTest/Owners_Manual.pdf') 
pages = loader.load_and_split()

print(len(pages))
print(pages[0].page_content)

import tiktoken 
tokenizer = tiktoken.get_encoding('cl100k_base')  
def tiktoken_len(text):
    tokens = tokenizer.encode(text)   
    return len(tokens)

import tiktoken 
tokenizer = tiktoken.get_encoding('cl100k_base')  
def tiktoken_len(text):
    tokens = tokenizer.encode(text)   
    return len(tokens)

print(pages[1].page_content) 
print("\nToken count: ", tiktoken_len(pages[1].page_content))

from langchain_text_splitters import RecursiveCharacterTextSplitter
text_splitter = RecursiveCharacterTextSplitter(     
    chunk_size=1000, 
    chunk_overlap=0, 
    length_function=tiktoken_len 
) 

texts = text_splitter.split_documents(pages)

print(len(texts[1].page_content))
print(tiktoken_len(texts[1].page_content))

EMBEDDING_MODEL_NAME = 'text-embedding-3-large'

from langchain_openai import AzureOpenAIEmbeddings  
embedding_model = AzureOpenAIEmbeddings(
                        azure_deployment=EMBEDDING_MODEL_NAME, 
                        chunk_size=1000)

examples = {
         "안녕하세요",     
         "제 이름은 홍길동 입니다.",     
         "이름이 무엇인가요?",     
         "랭체인은 유용합니다. ",
         "Hello World" 
         }  

embeddings = embedding_model.embed_documents(examples)

print("Embeddings:", embeddings)
print("Embedding dimension:", len(embeddings[0]))       
print("Number of embeddings:", embeddings[0]) 

from numpy import dot 
from numpy.linalg import norm 
import numpy as np  
def cos_sim(A, B):   
    return dot(A, B)/(norm(A)*norm(B))

from langchain_community.vectorstores import Chroma  

db = Chroma.from_documents(
             pages, 
             embedding=embedding_model,
             persist_directory="./chroma_db"
     )

 
