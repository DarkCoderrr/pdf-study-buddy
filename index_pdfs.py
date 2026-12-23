"""Read the PDFs and save them in Chroma.

Flow:  load -> split -> embed -> store on disk.
Run:   python index_pdfs.py
Check: python check.py 1
"""
import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

PDF_FOLDER = "pdfs"        # put your own PDFs in here
DB_FOLDER = "chroma_db"    # delete this folder after you add or change a PDF

embeddings = OllamaEmbeddings(model="nomic-embed-text")


def load_chunks():
    """Read every PDF in PDF_FOLDER and return a list of small chunks."""
    docs = []
    for name in os.listdir(PDF_FOLDER):
        if name.lower().endswith(".pdf"):
            path = os.path.join(PDF_FOLDER, name)
            docs.extend(PyPDFLoader(path).load())   # one Document per page

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return splitter.split_documents(docs)


def get_store():
    """Open the saved store, or build it the first time."""
    if os.path.exists(DB_FOLDER):
        return Chroma(persist_directory=DB_FOLDER, embedding_function=embeddings)
    return Chroma.from_documents(load_chunks(), embeddings, persist_directory=DB_FOLDER)


# This part runs only with "python index_pdfs.py", not when another file imports this one.
if __name__ == "__main__":
    store = get_store()
    for doc in store.similarity_search("How often should I water a Moonleaf?", k=2):
        print(doc.metadata["source"], "page", doc.metadata["page"] + 1)
        print("  ", doc.page_content[:100])
