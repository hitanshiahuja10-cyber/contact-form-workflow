"""
Contact Form Workflow - LangGraph version
Same workflow as the LangChain version, built as an explicit graph:

  append_or_update_sheet -> send_email -> END

Note: this n8n workflow has no AI/LLM step, so this graph has no agent
node either - just two plain function nodes, same as the n8n canvas.
"""

import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from typing import TypedDict

from dotenv import load_dotenv
import gspread
from google.oauth2.service_account import Credentials
from langgraph.graph import StateGraph, END

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


# ---------- 1. The "state" passed between nodes (like data flowing between n8n nodes) ----------
class FormState(TypedDict):
    name: str
    email_id: str
    phone_number: str
    submitted_at: str
    form_mode: str


# ---------- 2. Node: Append or update row in sheet ----------
def append_or_update_node(state: FormState) -> FormState:
    creds = Credentials.from_service_account_file(
        os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE"), scopes=SCOPES
    )
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.getenv("GOOGLE_SHEET_ID")).sheet1

    records = sheet.get_all_records()
    email_col_values = [str(r.get("email id", "")) for r in records]

    row = [
        state["name"],
        state["email_id"],
        state["phone_number"],
        state["submitted_at"],
        state["form_mode"],
    ]

    if state["email_id"] in email_col_values:
        row_index = email_col_values.index(state["email_id"]) + 2
        sheet.update(f"A{row_index}:E{row_index}", [row])
    else:
        sheet.append_row(row)

    return state


# ---------- 3. Node: Send a message (Gmail) ----------
def send_email_node(state: FormState) -> FormState:
    sender_email = os.getenv("GMAIL_ADDRESS")
    sender_password = os.getenv("GMAIL_APP_PASSWORD")

    body = f"hey {state['name']} welcome to scalixity. How can i help you?"

    msg = MIMEText(body, "plain")
    msg["Subject"] = "test email"
    msg["From"] = sender_email
    msg["To"] = state["email_id"]

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, state["email_id"], msg.as_string())

    return state


# ---------- 4. Build the graph ----------
def build_graph():
    graph = StateGraph(FormState)
    graph.add_node("append_or_update_sheet", append_or_update_node)
    graph.add_node("send_email", send_email_node)

    graph.set_entry_point("append_or_update_sheet")
    graph.add_edge("append_or_update_sheet", "send_email")
    graph.add_edge("send_email", END)

    return graph.compile()


# ---------- 5. Run it ----------
def main():
    app = build_graph()

    initial_state: FormState = {
        "name": input("Name: ").strip(),
        "email_id": input("Email id: ").strip(),
        "phone_number": input("Phone number: ").strip(),
        "submitted_at": datetime.now().isoformat(),
        "form_mode": "test",
    }

    app.invoke(initial_state)
    print("Done! Row saved to sheet and welcome email sent.")


if __name__ == "__main__":
    main()
