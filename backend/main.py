import os
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or "").strip()

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"status": "Jarvis ka Python dimag chal raha hai", "key_mili": bool(GEMINI_API_KEY)}

@app.post("/chat")
async def chat(req: ChatRequest):
    if not GEMINI_API_KEY:
        return {"reply": "Bhai, server par Gemini key hi nahi mili. Render me Environment check karo."}
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"
    payload = {
        "system_instruction": {
            "parts": [{"text": "Tum JARVIS ho, ek smart voice assistant. User Hinglish me baat kare toh Hinglish me hi jawab do. Jawab chhota rakho, 2-3 line, kyunki jawab awaaz me sunaya jayega."}]
        },
        "contents": [{"parts": [{"text": req.message}]}],
    }
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            res = await client.post(url, json=payload, headers={"x-goog-api-key": GEMINI_API_KEY})
        data = res.json()
        if "candidates" not in data:
            return {"reply": "Gemini ne error diya: " + str(data)[:300]}
        reply = data["candidates"][0]["content"]["parts"][0]["text"]
        return {"reply": reply}
    except Exception as e:
                return {"reply": "Python me error aaya: " + repr(e)} 
