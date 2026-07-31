# ChatterBox

ChatterBox is a lightweight Flet chat interface that searches the public web and
turns result snippets into a readable answer with clickable source links. It does
not require an API key.

Short factual questions receive the most relevant direct answer rather than a
dump of general search results. Broader prompts such as “tell me about…” still
receive a concise multi-source overview.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flet run main.py
```

Ask a question in the composer and press **Enter** or the send button. Internet
access is required for answers. Search results are provided by the `ddgs` package.

## Tests

```bash
pip install pytest
pytest
```
