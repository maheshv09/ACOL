from sqlalchemy.orm import Session
from src.models import RequestLog
import litellm

def log_request(
    db: Session,
    model_requested: str,
    model_routed: str,
    task_type: str,
    complexity_score: float,
    prompt_tokens: int,
    completion_tokens: int,
    latency_ms: float
):
    try:
        cost = litellm.cost_per_token(
            model=model_routed,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens
        )
        total_cost = cost[0] + cost[1]
    except Exception:
        total_cost = 0.0

    log_entry = RequestLog(
        model_requested=model_requested,
        model_routed=model_routed,
        task_type=task_type,
        complexity_score=complexity_score,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=prompt_tokens + completion_tokens,
        cost=total_cost,
        latency_ms=latency_ms
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry
