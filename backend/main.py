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

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"status": "Jarvis ka Python dimag chal raha hai"}

@app.post("/chat")
async def chat(req: ChatRequest):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
    payload = {
        "system_instruction": {
            "parts": [{"text": "Tum JARVIS ho, ek smart voice assistant. User Hinglish me baat kare toh Hinglish me hi jawab do. Jawab chhota rakho, 2-3 line, kyunki jawab awaaz me sunaya jayega."}]
        },
        "contents": [{"parts": [{"text": req.message}]}],
    }
    async with httpx.AsyncClient(timeout=30) as client:
        res = await client.post(url, json=payload, headers={"x-goog-api-key": GEMINI_API_KEY})
    data = res.json()
    reply = data["candidates"][0]["content"]["parts"][0]["text"]
    return {"reply": reply}
