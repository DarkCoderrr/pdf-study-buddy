# PDF Study Buddy

Chat with your own PDFs in the terminal. Ask a question and get an answer with the page it came from, or say "quiz me on ..." and get a short multiple-choice quiz.

It runs on your own computer with [Ollama](https://ollama.com). No API key and no paid service are needed.

## Purpose

Reading notes again is a slow way to study. This app helps you find an answer quickly, check it on the page it came from, and test yourself.

It is also a small, readable example of how to build a RAG app (search your documents first, then let the model answer) with [LangChain](https://docs.langchain.com).

## What it does

- Reads every PDF in the `pdfs` folder
- Answers only from your PDFs, and is told to say it doesn't know when the answer isn't there
- Shows the file name and page number for each answer
- Remembers the chat, so "How often should I water **it**?" works
- Shows the answer while it is being written
- Makes a quiz with 3 questions and counts your score

## Example

```
You: How often should I water a Moonleaf?
Water it once every 9 days with 250 ml of water.
Sources: ['moonleaf_notes.pdf, page 2']

You: quiz me on watering a Moonleaf

How much water does a Moonleaf need?
  a) 100 ml
  b) 250 ml
  c) 500 ml
Your answer: b
Correct!
```

The model's words and the listed pages can be different each time. The Moonleaf is a made-up plant from the sample PDF, so a right answer must come from the PDF.

## What you need

| Tool | Why |
|---|---|
| [Python](https://www.python.org/downloads/) 3.12 or 3.13 | Runs the app |
| [Git](https://git-scm.com/downloads) | Downloads this project |
| [Ollama](https://ollama.com/download) | Runs the models on your computer |
| About 8 GB of free disk space | For the models |

A graphics card with 8 GB of memory or more is a good idea. Without one, the app is much slower.

## Install

The commands are for Windows PowerShell. On Mac or Linux, use `source .venv/bin/activate` in step 3.

1. Download the two models:

   ```powershell
   ollama pull qwen3.5:9b
   ollama pull nomic-embed-text
   ```

2. Download this project:

   ```powershell
   git clone https://github.com/DarkCoderrr/pdf-study-buddy.git
   cd pdf-study-buddy
   ```

3. Make a virtual environment and install the packages:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

   If PowerShell blocks the activate script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

## Use it

```powershell
python study_buddy.py
```

Type a question, `quiz me on <topic>`, or `exit`. The first start takes longer, because it reads the PDFs and saves them in `chroma_db`.

**To use your own PDFs:** copy them into `pdfs`, delete the `chroma_db` folder, and start the app again. Scanned PDFs (pictures of pages) don't work, because they have no text to read.

**To use another model:** pull it with Ollama and change `MODEL` in `config.py`. It must support tool calling.

## How it works

```
your message -> the model picks a tool
                  |-> answer_question -> rewrite -> search -> answer + sources
                  |-> start_quiz      -> search -> quiz -> questions in the terminal
                  |-> no tool         -> a normal reply
```

| File | What it does |
|---|---|
| `study_buddy.py` | The app: the model picks a tool and the app runs it |
| `index_pdfs.py` | Reads the PDFs, cuts them into chunks and saves them in Chroma |
| `answer.py` | Finds the right chunks and answers with sources |
| `quiz.py` | Makes the quiz and asks it |
| `config.py` | The name of the chat model |
| `check.py` | Checks each part: `python check.py 1`, then `2`, `3` and `4` |

## Privacy and security

- Your PDFs are read on your computer, and the models run there too.
- Git ignores your PDFs, the `chroma_db` folder (it holds text from your PDFs) and `.env` files, so they are not uploaded by accident.
- The app needs no passwords or keys. Never put any in the code.
- If you turned on LangSmith tracing on your computer (`LANGSMITH_TRACING=true`), your questions and PDF text are sent to LangSmith. Turn it off for private PDFs.
- The app doesn't check who is using it. It is made for one person on one computer, not for a public website.

## Limits

- The model can make mistakes, in answers and in quizzes. Check the page it lists.
- The chat is forgotten when you close the app.

## License

Copyright 2026 DarkCoderrr. Licensed under the [Apache License 2.0](LICENSE).
