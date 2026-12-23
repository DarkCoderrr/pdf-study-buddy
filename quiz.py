"""Make a multiple-choice quiz from the PDFs.

Flow:  search -> the model fills in a Quiz object -> ask it in the terminal.
Run:   python quiz.py
Check: python check.py 3
"""
from typing import Literal

from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

from answer import llm, retriever


class QuizQuestion(BaseModel):
    """One multiple-choice question."""
    question: str = Field(description="The question")
    a: str = Field(description="Option A")
    b: str = Field(description="Option B")
    c: str = Field(description="Option C")
    correct: Literal["a", "b", "c"] = Field(description="Letter of the correct option")


class Quiz(BaseModel):
    """A short quiz."""
    questions: list[QuizQuestion]


quiz_prompt = ChatPromptTemplate.from_messages([
    ("system", "Write exactly 3 multiple-choice questions, using only the context.\n\nContext:\n{context}"),
    ("human", "Topic: {topic}"),
])
quiz_chain = quiz_prompt | llm.with_structured_output(Quiz)


def make_quiz(topic):
    """Return a Quiz with 3 questions about the topic, made only from the PDFs."""
    found = retriever.invoke(topic)
    context = "\n\n".join(doc.page_content for doc in found)
    return quiz_chain.invoke({"context": context, "topic": topic})


def run_quiz(quiz):
    """Ask each question in the terminal and count the points."""
    score = 0
    for q in quiz.questions:
        print(f"\n{q.question}\n  a) {q.a}\n  b) {q.b}\n  c) {q.c}")
        if input("Your answer: ").strip().lower() == q.correct:
            print("Correct!")
            score += 1
        else:
            print("No, it was", q.correct)
    print(f"\nScore: {score} of {len(quiz.questions)}")


if __name__ == "__main__":
    run_quiz(make_quiz("watering a Moonleaf"))
