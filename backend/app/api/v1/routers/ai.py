from google import genai
from google.genai import types
from dotenv import load_dotenv
from fastapi import APIRouter
from pydantic import BaseModel
import json
import os
import time
import asyncio

load_dotenv()

router = APIRouter()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

PRIMARY_MODEL = "gemini-2.5-flash-lite"
FALLBACK_MODEL = "gemini-2.0-flash-lite"

SAFETY = [
    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF"),
    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
]

class ChatRequest(BaseModel):
    message: str
    context: dict = {}

async def _call_gemini(model_name: str, system_prompt: str, user_message: str):
    response = client.models.generate_content(
        model=model_name,
        contents=[system_prompt, user_message],
        config=types.GenerateContentConfig(safety_settings=SAFETY)
    )
    return response.text

@router.post("/chat")
async def ai_chat(request: ChatRequest):
    if not client:
        return {"reply": "Gemini API key not configured. Set GEMINI_API_KEY environment variable to enable AI chat."}

    system_prompt = f"""You are ASSBI Data Analyst. You ONLY analyze the surveillance data provided below.
Do not invent numbers. If data is empty, say so clearly.
Answer in a clear, concise way. Use bullet points or tables when helpful.

=== LIVE DATA SNAPSHOT ===
CAMERAS: {json.dumps(request.context.get('cameras', []), default=str)[:3000]}
LOGS: {json.dumps(request.context.get('logs', []), default=str)[:3000]}
LOCATIONS: {json.dumps(request.context.get('locations', []), default=str)[:1000]}
"""

    for model_name in (PRIMARY_MODEL, FALLBACK_MODEL):
        try:
            text = await _call_gemini(model_name, system_prompt, request.message)
            return {"reply": text}
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                print(f"[GEMINI] {model_name} quota exceeded, {'retrying with fallback...' if model_name == PRIMARY_MODEL else 'giving up.'}")
                await asyncio.sleep(2)
                continue
            if "API_KEY_INVALID" in error_msg or "API key not valid" in error_msg:
                return {"reply": "Gemini API key is invalid. Check https://aistudio.google.com/apikey and update backend/.env"}
            return {"reply": f"Gemini API error: {error_msg}"}

    return {"reply": "All Gemini models are currently rate-limited. Please wait a minute and try again."}
