# Contact Form Workflow — LangChain & LangGraph

Python re-implementation of an n8n workflow. Original n8n flow:

```
On form submission -> Append or update row in sheet -> Send a message (Gmail)
```

This workflow has **no AI/LLM step** in the original n8n version, so there's
no Gemini call here either - it's just two plain steps wired together.

- `langchain-version/` — steps chained with LangChain's `RunnableLambda`
- `langgraph-version/` — same steps as a LangGraph graph (2 nodes)

## 1. Setup

```bash
cd contact-form-workflow/langchain-version   # or langgraph-version
python -m venv venv
venv\Scripts\activate           # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```

## 2. Connect to Google Sheets

Same as the inventory chatbot project — uses a service account:

1. https://console.cloud.google.com/ -> create/select a project.
2. Enable **Google Sheets API** and **Google Drive API**.
3. "APIs & Services" -> "Credentials" -> "Create Credentials" ->
   "Service account" -> create it.
4. Open the service account -> "Keys" -> "Add Key" -> "Create new key" ->
   JSON. Rename the downloaded file to `credentials.json` and place it in
   this project folder.
5. Open `credentials.json`, copy the `"client_email"` value.
6. Open your Google Sheet, click "Share", add that email with Editor access
   (Editor, not Viewer, since this workflow writes rows).
7. Copy the sheet ID from its URL and put it in `.env` as `GOOGLE_SHEET_ID`.

Your sheet's first row (headers) should be: `name`, `email id`,
`phone number`, `submittedAt`, `formMode` — same column order n8n used.

## 3. Gmail setup

In `.env`, fill in:
- `GMAIL_ADDRESS` — your Gmail address
- `GMAIL_APP_PASSWORD` — Google Account -> Security -> 2-Step Verification ->
  App Passwords -> generate one for "Mail"

## 4. Run it

```bash
python main.py
```

It asks for name, email, and phone number, then saves/updates that row in
the sheet and sends the welcome email - exactly like the n8n form.

## How each n8n node maps to code

| n8n node                          | Code equivalent                          |
|-------------------------------------|--------------------------------------------|
| On form submission                  | `input()` prompts in `main()`              |
| Append or update row in sheet       | `append_or_update_row()` / `_node()`       |
| Send a message (Gmail)              | `send_message()` / `send_email_node()`     |
