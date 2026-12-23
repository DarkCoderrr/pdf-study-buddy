"""Answer questions from the PDFs, with memory, streaming and sources.

Flow:  rewrite the question -> search -> stream the answer -> show the sources.
Run:   python answer.py
Check: python check.py 2
"""
import os

from langchain_ollama import ChatOllama
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from config import MODEL
from index_pdfs import get_store

llm = ChatOllama(model=MODEL, temperature=0, reasoning=False)
retriever = get_store().as_retriever(search_kwargs={"k": 3})

# Chain 1: history + follow-up question -> a full question.
rewrite_prompt = ChatPromptTemplate.from_messages([
    ("system", "Rewrite the user's last question so it makes sense without the chat. "
               "Do not answer it. Return only the question."),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])
rewrite_chain = rewrite_prompt | llm | StrOutputParser()

# Chain 2: context + history + question -> the answer.
answer_prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer only from the context. If the answer is not in it, say you don't know.\n\nContext:\n{context}"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])
answer_chain = answer_prompt | llm | StrOutputParser()


def rewrite_question(question, history):
    """Turn a follow-up like "How often should I water it?" into a full question."""
    if not history:   # first question: nothing to add
        return question
    return rewrite_chain.invoke({"history": history, "question": question})


def get_sources(found):
    """Turn the found chunks into a list like ["moonleaf_notes.pdf, page 2"]."""
    sources = []
    for doc in found:
        name = os.path.basename(doc.metadata["source"])   # "pdfs/a.pdf" -> "a.pdf"
        page = doc.metadata["page"] + 1                   # the loader counts pages from 0
        source = f"{name}, page {page}"
        if source not in sources:
            sources.append(source)
    return sources


def ask(question, history):
    """Print the answer while it is written, then the sources. Return the answer."""
    found = retriever.invoke(rewrite_question(question, history))
    context = "\n\n".join(doc.page_content for doc in found)

    answer = ""
    for piece in answer_chain.stream({"context": context, "history": history, "question": question}):
        print(piece, end="", flush=True)
        answer += piece

    history.append(HumanMessage(question))
    history.append(AIMessage(answer))
    print("\nSources:", get_sources(found))
    return answer


if __name__ == "__main__":
    history = []
    for question in ["What is a Moonleaf?", "How often should I water it?"]:
        print("\nQ:", question)
        ask(question, history)
