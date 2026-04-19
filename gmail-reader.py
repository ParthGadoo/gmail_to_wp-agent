import os.path
import base64

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from ai_service import analyze_email
from whatsapp_service import send_whatsapp

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_email_service():
    creds = None
    if(os.path.exists('token.json')):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        with open('token.json','w') as token:
            token.write(creds.to_json())

    return build('gmail','v1', credentials=creds)


def get_latest_emails():
    service = get_email_service()

    results = service.users().messages().list(userId='me',maxResults=5).execute()
    messages = results.get('messages',[])

    emails = []

    for msg in messages:
        msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()

        headers = msg_data['payload']['headers']

        subject = ""
        sender = ""

        for h in headers:
            if h['name'] == 'Subject':
                subject = h['value']
            if h['name'] == 'From':
                sender = h['value']

        snippet = msg_data.get('snippet', '')

        emails.append({
            "subject": subject,
            "sender": sender,
            "snippet": snippet
        })
    
    return emails


if __name__ == "__main__":
    emails = get_latest_emails()

    for e in emails:

        result = analyze_email(
            subject=e["subject"],
            sender=e["sender"],
            body=e["snippet"]
        )

        print("------")
        print("Subject:", e["subject"])
        print("Important:", result["important"])

        if result["important"]:
            message = f"""
    Important Email

    From: {e['sender']}
    Subject: {e['subject']}

    Summary:
    {result['summary']}
    """

            send_whatsapp(message)
            print("Sent to WhatsApp")