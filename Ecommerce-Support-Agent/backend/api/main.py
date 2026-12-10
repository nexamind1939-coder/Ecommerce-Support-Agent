
import sys
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import CrewAI workflow instead of the old direct DeepSeek agent.
from backend.crew.workflow import run_customer_support

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("nexashop.api")

app = FastAPI(
    title="NexaShop Ecommerce Support API",
    description="CrewAI + DeepSeek + FastMCP + RAG + Gmail API",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    route: str


@app.get("/")
async def home():
    return {
        "application": "NexaShop Ecommerce Support",
        "status": "running",
        "architecture": "Streamlit + FastAPI + CrewAI + DeepSeek + FastMCP + RAG",
        "version": "3.0.0",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "llm": "DeepSeek",
        "orchestration": "CrewAI",
        "mcp": "FastMCP",
        "gmail": "Gmail API OAuth",
        "documentation": "/docs",
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    try:
        reply = await run_in_threadpool(
            run_customer_support,
            message,
        )

        return ChatResponse(
            reply=str(reply),
            route="CREWAI_DEEPSEEK_MCP",
        )

    except Exception:
        logger.exception("NexaShop CrewAI workflow failed")

        raise HTTPException(
            status_code=500,
            detail="NexaShop CrewAI workflow encountered an error.",
        )
