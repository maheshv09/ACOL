from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.database import get_db
from src.models import RequestLog
import os

router = APIRouter()

templates_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")
templates = Jinja2Templates(directory=templates_dir)

@router.get("/dashboard", response_class=HTMLResponse)
async def get_dashboard(request: Request, db: Session = Depends(get_db)):
    total_requests = db.query(RequestLog).count()
    total_cost = db.query(func.sum(RequestLog.cost)).scalar() or 0.0
    total_tokens = db.query(func.sum(RequestLog.total_tokens)).scalar() or 0
    
    model_stats = db.query(
        RequestLog.model_routed, 
        func.count(RequestLog.id)
    ).group_by(RequestLog.model_routed).all()
    
    recent_logs = db.query(RequestLog).order_by(RequestLog.timestamp.desc()).limit(10).all()

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total_requests": total_requests,
        "total_cost": f"${total_cost:.4f}",
        "total_tokens": total_tokens,
        "model_stats": model_stats,
        "recent_logs": recent_logs
    })
