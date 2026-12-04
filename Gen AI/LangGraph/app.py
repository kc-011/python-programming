import os
import uuid
import gradio as gr
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.checkpoint.postgres import PostgresSaver

load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')
pool = ConnectionPool(conninfo=DATABASE_URL, min_size=1, max_size=10,
                      kwargs={'autocommit':True, 'row_factory':dict_row})

pool.wait()
def initialize_db():
    with pool.connection() as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, username VARCHAR(100) UNIQUE NOT NULL, password TEXT NOT NULL)')
        conn.execute("""CREATE TABLE IF NOT EXISTS chat_threads (thread_id
        VARCHAR(100) PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
        title TEXT DEFAULT 'New Conversation', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
        """)

initialize_db()

def authenticate(username, password):
    with pool.connection() as conn:
        user = conn.execute('SELECT password FROM users WHERE username= %s', (username,)).fetchone()
    if not user:
        return False
    return user['password'] == password

checkpointer = PostgresSaver(pool)
checkpointer.setup()

GROQ = os.getenv('GROQ_API_KEY')
llm = ChatOpenAI(model= 'openai/gpt-oss-120b', api_key=GROQ, base_url=os.getenv('GROQ_BASE_URL'), temperature=0.7)
agent = create_agent(model=llm, tools=[], system_prompt=("""
    You are a helpful AI teaching assistant.
    Answer questions clearly and provide examples.
"""), checkpointer=checkpointer)


def get_user_id(username):
    with pool.connection() as conn:
        user = conn.execute('SELECT id FROM users WHERE username = %s', (username,)).fetchone()
    if not user:
        raise PermissionError('User Not Found')
    return user['id']

def create_convo(user_id):
    thread_id = str(uuid.uuid4())
    with pool.connection() as conn:
        conn.execute('INSERT INTO chat_threads (thread_id, user_id, title) VALUES (%s, %s, %s)',
                     (thread_id, user_id, 'New Conversation'))
        return thread_id

def get_user_convo(user_id):
    with pool.connection() as conn:
        rows = conn.execute('SELECT thread_id, title FROM chat_threads WHERE user_id = %s ORDER BY created_at DESC',
                     (user_id,)).fetchall()
    return [(row['title'], row['thread_id']) for row in rows]

#im done w this bruh