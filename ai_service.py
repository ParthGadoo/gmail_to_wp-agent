from openai import OpenAI
import json
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()


def analyze_email(subject:str, sender:str, body:str):
    prompt = f"""
You are an intelligent email assistant.

Analyze the email and response in JSON format ONLY.


STRICT RULES:
- Mark as important if it involved work, money, personal communication, or action required.
- Ignore promotions, spam, newsletters.
- Respond ONLY with valid JSON
- DO NOT include explanations, markdown, or text outside JSON
- Always include all fields

Email:
Subject: {subject}
From: {sender}
Body: {body}


Output format:
{{
    "important: true/false,
    "reason":"why",
    "summary":"2 line summary if important, else empty"
}}
"""
    respone = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}],
        temperature=0
    )

    content = respone.choices[0].message.content
    return safe_parse(content)


def safe_parse(content:str):
    try:
        content = content.strip().replace("```json", "").replace("```", "")
        data = json.loads(content)

        return {
            "important": data.get("important", False),
            "reason": data.get("reason", ""),
            "summary": data.get("summary", "")
        }

    except:
        return {
            "important": False,
            "reason": "Parsing failed",
            "summary": ""
        }