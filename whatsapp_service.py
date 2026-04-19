from twilio.rest import Client
import os

ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")

client = Client(ACCOUNT_SID, AUTH_TOKEN)

def send_whatsapp(message:str):
    msg = client.messages.create(
        body=message,    
        from_='whatsapp:+14155238886',
        to='whatsapp:+916006234001'
    )
    return msg.sid