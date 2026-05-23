from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from src.database import engine, Base
from src.router import router as chat_router
from src.api.dashboard import router as dashboard_router

# Load environment variables
load_dotenv()

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ACOL Proxy", description="Adaptive Cognition Optimization Layer API Proxy", version="0.1.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router)
app.include_router(dashboard_router)

@app.get("/")
async def root():
    return {"message": "ACOL Proxy is running. Access the dashboard at /dashboard"}
