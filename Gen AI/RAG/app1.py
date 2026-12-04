from dotenv import load_dotenv
import gradio as gr
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
import os

load_dotenv()
from local_embedding import LocalEmbeddings
embeddings = LocalEmbeddings()
# embeddings = OpenAIEmbeddings(model="gemini-embedding-001", api_key=os.getenv('GEMINI_API_KEY'), base_url=os.getenv('GEMINI_BASE_URL'),
#                             check_embedding_ctx_length=False,
#                             chunk_size=100)
vectorstore = Chroma(persist_directory='./chroma_db', embedding_function=embeddings,
                     collection_name='hcverma')
retriever = vectorstore.as_retriever(search_type='similarity', search_kwargs={'k':3})
GROQ = os.getenv('GROQ_API_KEY')
llm = ChatOpenAI(model= 'openai/gpt-oss-120b', api_key=GROQ, base_url=os.getenv('GROQ_BASE_URL'))
prompt = ChatPromptTemplate.from_template("""
You are a helpful AI assistant.

Answer the question using ONLY the
provided context.

If the answer is not available in the
context, say:
"I could not find this information
in the provided document."

Context:
{context}

Previous conversation:
{history}

Question:
{question}

Answer:
""")

def chatbot(message, history):
    docs = retriever.invoke(message)
    context = "\n\n".join(doc.page_content for doc in docs)
    chat_history = "\n".join(f"{item['role']}:{item['content']}" for item in history)
    formatted_prompt = prompt.invoke({
        'context':context,
        'history':chat_history,
        'question':message
    })
    response = llm.invoke(formatted_prompt)
    answer = response.content
    sources = list(set(f"Page {doc.metadata.get('page', 0) + 1}" for doc in docs))
    answer += "\n\nSources: " + ", ".join(sources)
    return answer

demo = gr.ChatInterface(fn=chatbot,title="RAG Based PDF Chatbot",description="Ask questions from your PDF document.")
demo.launch()
