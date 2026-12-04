import os
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
#from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()
pdf_path = r"C:\Users\Karan\Downloads\concepts_of_physics_by_h.c._verma_volume_1.pdf"
reader = PdfReader(pdf_path)
documents = []
for page_number, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    if text.strip():
        doc = Document(page_content=text,metadata={"source": pdf_path,"page": page_number})
        documents.append(doc)
print("Total pages:", len(reader.pages))
print("Extracted documents:", len(documents))

text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000,chunk_overlap=200)
chunks = text_splitter.split_documents(documents)
print("Total chunks:", len(chunks))

from local_embedding import LocalEmbeddings
embeddings = LocalEmbeddings()
#embeddings = OpenAIEmbeddings(model="gemini-embedding-001", api_key=os.getenv('GEMINI_API_KEY'), base_url=os.getenv('GEMINI_BASE_URL'),
#                            check_embedding_ctx_length=False,
#                            chunk_size=100)

vectorstore = Chroma.from_documents(documents=chunks,embedding=embeddings,persist_directory
="./chroma_db",collection_name="hcverma")
print("Documents successfully stored in ChromaDB!")
