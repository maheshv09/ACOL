import litellm
import time
from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.telemetry import log_request
import os

router = APIRouter()

def analyze_complexity(messages: list) -> tuple:
    text = " ".join([m.get("content", "") for m in messages if isinstance(m.get("content"), str)]).lower()
    
    complexity = 0.1
    task_type = "general"
    
    if "refactor" in text or "architecture" in text or "design" in text:
        complexity = 0.9
        task_type = "architecture"
    elif "bug" in text or "fix" in text or "error" in text:
        complexity = 0.6
        task_type = "debug"
    elif "typo" in text or "comment" in text or "format" in text:
        complexity = 0.2
        task_type = "formatting"
        
    if len(text) > 5000:
        complexity = min(1.0, complexity + 0.3)
        
    return complexity, task_type

def route_model(requested_model: str, complexity: float) -> str:
    if complexity > 0.8:
        return "groq/llama-3.3-70b-versatile"
    elif complexity > 0.4:
        return "groq/mixtral-8x7b-32768"
    else:
        return "groq/llama-3.1-8b-instant"

@router.post("/v1/chat/completions")
async def chat_completions(request: Request, db: Session = Depends(get_db)):
    body = await request.json()
    requested_model = body.get("model", "gpt-4")
    messages = body.get("messages", [])
    
    complexity, task_type = analyze_complexity(messages)
    routed_model = route_model(requested_model, complexity)
    
    body["model"] = routed_model
    
    # We remove streaming for MVP simplicity, or we would need a StreamingResponse
    stream = body.pop("stream", False)
    
    start_time = time.time()
    try:
        if stream:
            # For simplicity in MVP, we just don't support streaming perfectly or we just wait for full response
            # Agents often stream, so we should support it in future. For now, force non-streaming for metrics.
            pass
        response = await litellm.acompletion(**body)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    latency = (time.time() - start_time) * 1000
    
    prompt_tokens = response.usage.prompt_tokens if hasattr(response, 'usage') and response.usage else 0
    completion_tokens = response.usage.completion_tokens if hasattr(response, 'usage') and response.usage else 0
    
    log_request(
        db=db,
        model_requested=requested_model,
        model_routed=routed_model,
        task_type=task_type,
        complexity_score=complexity,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        latency_ms=latency
    )
    
    return response.model_dump()
