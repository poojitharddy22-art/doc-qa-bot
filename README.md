# Policy Q&A and Statement Checker

Ask questions about your own PDF documents, and fact-check statements against them. Every answer shows the page it came from, and every quote is verified word for word. It runs fully on your computer with a free local model, so your documents never leave your machine.

## Demo

**Ask a question** and get an answer with its source page:

![Ask a question](docs/images/ask-question.png)

**Check a statement** and get Supported, Contradicted or Not mentioned, with the evidence:

![Check a statement](docs/images/check-statement.png)

**Check a whole paragraph**, one verdict per sentence, with a CSV report:

![Check a paragraph](docs/images/check-paragraph.png)

<!-- Add a short demo GIF here later: ![Demo](docs/images/demo.gif) -->

## Features

- **Q&A with citations.** Answers come only from your documents and name the file and page.
- **Statement checker.** A statement is judged as Supported, Contradicted or Not mentioned, with the supporting quote.
- **Paragraph checker.** Paste a paragraph and every sentence gets its own verdict, with a downloadable CSV.
- **Verified quotes.** Code checks that the quoted words really appear in the cited page, and flags the ones that don't.
- **"No evidence, no verdict."** A verdict without a real source passage is downgraded to Not mentioned.
- **Private by default.** Runs with Ollama locally. Switching to Claude is a one-line change in `.env`.

## How it works

```
PDFs -> split into pages -> split into overlapping chunks -> embed (384-number vectors)
     -> store in ChromaDB

Question or statement -> embed -> find the closest chunks -> prompt the LLM with
the excerpts -> structured JSON answer -> verify the quote -> show verdict + page
```

## Tech stack

| Part | Tool | Why |
|---|---|---|
| PDF reading | pypdf | Simple, pure Python |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) | Free, small, runs on CPU |
| Vector database | ChromaDB | Local, persistent, no server |
| LLM | Ollama (llama3.2), or Claude | Free and private, or stronger |
| Structured output | pydantic + JSON schema | Forces a reliable answer shape |
| Interface | Streamlit | A working UI in pure Python |

## Quick start

You need Python 3.10 or newer and [Ollama](https://ollama.com).

```bash
git clone https://github.com/poojitharddy22-art/doc-qa-bot.git
cd doc-qa-bot

python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

ollama pull llama3.2

copy .env.example .env         # macOS/Linux: cp .env.example .env
```

Add a PDF to try it. A fictional sample handbook is included:

```bash
copy sample_data\northwind_handbook_sample.pdf data\docs\    # macOS/Linux: cp
python -m streamlit run app.py
```

Then click **Rebuild index** in the sidebar. Try the questions `How many days do I have to submit an expense claim?` and the statement `Original receipts are required for expenses over $50.`

**Use Claude instead of Ollama:** in `.env`, set `LLM_PROVIDER=anthropic` and add your `ANTHROPIC_API_KEY`. Never commit `.env`.

`requirements-lock.txt` lists the exact versions this project was tested with.

## Evaluation

The statement checker was tested on 31 hand-written statements about a public sample handbook ([download](https://microsoft.github.io/mcs-labs/labs/mcs-orchestration/company_policies_sample.pdf), not included in this repo). Run it with `python -m evaluation.run_eval`.

| Kind of statement | Correct |
|---|---|
| Exact | 6/6 |
| Paraphrase | 3/5 |
| Number changed | 5/5 |
| Flipped meaning | 4/4 |
| Not mentioned | 8/9 |
| Compound (two claims) | 2/2 |
| **Overall** | **28/31 (90%)** |

- **False "Supported" answers: 0.** This is the most harmful mistake, so it is tracked on its own.
- Search found the right passage in 20 of 22 applicable cases (91%). The remaining mistakes were reasoning errors by the small model, not search failures.
- **Caveat:** 31 cases is a small sample, and I tuned the prompt while looking at some of them, so real accuracy on unseen statements is probably a little lower.

## Known limitations

- A small local model (llama3.2, 3B) sometimes makes arithmetic or inference mistakes, for example failing to see that "$50 is under the $75 limit". It tends to fail safe, saying "Not mentioned", but a larger model would do better.
- A "Not mentioned" result means the documents don't say, not that the statement is false.
- Only text PDFs are supported. Scanned PDFs need OCR.
- Each check takes about 15 seconds on a laptop CPU.

## Project structure

```
app.py                       Streamlit main page (Q&A and statement checker)
pages/                       Extra Streamlit page: paragraph checker
src/loader.py                Read PDFs page by page
src/chunker.py               Split pages into overlapping chunks
src/embedder.py              Turn text into vectors
src/vectorstore.py           ChromaDB storage and search
src/llm.py                   Ollama / Claude switch
src/rag.py                   Question answering
src/checker.py               Statement checking and quote verification
src/paragraph.py             Sentence splitting and paragraph report
evaluation/                  Test cases and the evaluation script
sample_data/                 Fictional sample handbook
```

## Troubleshooting (Windows)

- **"An Application Control policy has blocked this file"** when running `streamlit` or `pip`: run them through Python, for example `python -m streamlit run app.py` and `python -m pip install ...`.
- **"Kernels are not available"** from sentence-transformers: the code sets `USE_HUB_KERNELS=NO` before importing it. Do not install the `kernels` package.

## What I learned

-How RAG works, end to end.I built each stage myself: reading PDFs, splitting them into overlapping chunks, turning chunks into vectors, searching them, and giving the best passages to a language model. The part that surprised me was how much of the quality comes from the retrieval step, not the model.
-A relevance score can't tell me whether a question is answerable. A question about the CEO's salary and a question about the dress code both scored similar match values, but neither was answered in the document. I needed a score cutoff and a rule in the prompt telling the model to say "I couldn't find this".
-Never trust the model's citations without checking them.The model sometimes quoted the right words but named the wrong excerpt. I added code that checks the quote really appears in the cited page and re-points it if it doesn't, and the app shows whether the quote was verified.
-Six passing tests don't mean it works.My first six statements all passed, but they were easy. When I wrote 31 test cases (changed numbers, paraphrases, statements the document never mentions), I found real mistakes, like the model confusing "a day" with "24 hours".
- Separate retrieval errors from reasoning errors. In my evaluation, search found the right passage 91% of the time. Almost every mistake came from the small local model's reasoning, so changing the chunk size would have been wasted effort.
- Prompt changes are risky. One change fixed two cases and broke three others, so I learned to re-run the whole evaluation after every change and to watch the number that matters most, which is false "Supported" answers.
- Real-world setup problems are part of the job. I worked through Windows blocking some Python files and OneDrive syncing my project folder, and I documented the fixes in the README.

## License

MIT. See [LICENSE](LICENSE).