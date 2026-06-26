"""
Contact Form Workflow - LangChain version
Replicates the n8n workflow:
  On form submission -> Append or update row in sheet -> Send a message (Gmail)

Note: this workflow doesn't use any AI/LLM in n8n, so there's no Gemini call
here either. We still use LangChain's RunnableLambda to "chain" the steps
together, the same way LangChain chains the AI steps in the other workflows.
"""

import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText

from dotenv import load_dotenv
import gspread
from google.oauth2.service_account import Credentials
from langchain_core.runnables import RunnableLambda

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


# ---------- 1. Append or update row in sheet (same as n8n's "Append or update row in sheet") ----------
def append_or_update_row(data: dict) -> dict:
    creds = Credentials.from_service_account_file(
        os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE"), scopes=SCOPES
    )
    client = gspread.authorize(creds)
    sheet = client.open_by_key(os.getenv("GOOGLE_SHEET_ID")).sheet1

    records = sheet.get_all_records()
    email_col_values = [str(r.get("email id", "")) for r in records]

    row = [
        data["name"],
        data["email id"],
        data["phone number"],
        data["submittedAt"],
        data["formMode"],
    ]

    if data["email id"] in email_col_values:
        # matchingColumns was "email id" in n8n -> update the existing row
        row_index = email_col_values.index(data["email id"]) + 2  # +2: header row + 1-indexed
        sheet.update(f"A{row_index}:E{row_index}", [row])
    else:
        sheet.append_row(row)

    return data


# ---------- 2. Send a welcome message (same as n8n's "Send a message" Gmail node) ----------
def send_message(data: dict) -> dict:
    sender_email = os.getenv("GMAIL_ADDRESS")
    sender_password = os.getenv("GMAIL_APP_PASSWORD")

    body = f"hey {data['name']} welcome to scalixity. How can i help you?"

    msg = MIMEText(body, "plain")
    msg["Subject"] = "test email"
    msg["From"] = sender_email
    msg["To"] = data["email id"]

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, data["email id"], msg.as_string())

    return data


# ---------- 3. Chain the steps together (same as n8n's arrows connecting the nodes) ----------
chain = RunnableLambda(append_or_update_row) | RunnableLambda(send_message)


# ---------- 4. Run it (this is the "On form submission" trigger, simulated via input()) ----------
def main():
    name = input("Name: ").strip()
    email = input("Email id: ").strip()
    phone = input("Phone number: ").strip()

    form_data = {
        "name": name,
        "email id": email,
        "phone number": phone,
        "submittedAt": datetime.now().isoformat(),
        "formMode": "test",
    }

    chain.invoke(form_data)
    print("Done! Row saved to sheet and welcome email sent.")


if __name__ == "__main__":
    main()
