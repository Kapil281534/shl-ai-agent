from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models import ChatRequest
from app.agent import generate_reply

app = FastAPI()

# CORS FIX
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "SHL Assessment Recommender API Running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }

@app.post("/chat")
def chat(request: ChatRequest):

    response = generate_reply(request.messages)

    return response