"""The study buddy app. Start here.

Flow:  the model picks a tool: answer a question or start a quiz.
Run:   python study_buddy.py
Check: python check.py 4
"""
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from answer import ask, llm
from quiz import make_quiz, run_quiz

history = []

RULES = SystemMessage(
    "You are a study buddy for the user's PDFs. "
    "Use answer_question for every question, and copy the user's words exactly. "
    "Use start_quiz when the user wants a quiz or a test. "
    "For a greeting or thanks, just reply."
)


@tool
def answer_question(question: str) -> str:
    """Answer a question from the user's PDFs."""
    return ask(question, history)


@tool
def start_quiz(topic: str) -> str:
    """Quiz the user on a topic from their PDFs."""
    run_quiz(make_quiz(topic))
    return "Quiz finished."


# Tool name -> tool, so we can find the one the model asked for.
tools = {"answer_question": answer_question, "start_quiz": start_quiz}
llm_with_tools = llm.bind_tools(list(tools.values()))


def pick_tool(message):
    """Send the message to the model with the tools. Return its reply (an AIMessage)."""
    return llm_with_tools.invoke([RULES, HumanMessage(message)])


def handle(message):
    """Run the tool the model picked, or print its reply if it picked none."""
    reply = pick_tool(message)
    if not reply.tool_calls:   # no tool wanted: just a normal reply
        print(reply.content)
    for call in reply.tool_calls:
        # The tools print for themselves, so the result does not go back to the model here.
        tools[call["name"]].invoke(call["args"])


if __name__ == "__main__":
    print('Ask about your PDFs, say "quiz me on ...", or type exit.')
    while True:
        message = input("\nYou: ").strip()
        if message.lower() == "exit":
            break
        if message:
            handle(message)
