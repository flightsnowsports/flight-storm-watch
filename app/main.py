from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from sqlalchemy.orm import Session
from app.api.public import build_dashboard, router
from app.config import get_settings
from app.dashboard_html import render_dashboard
from app.database import Base, engine, get_db
s=get_settings()
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine); yield
app=FastAPI(title=s.app_name,version="2.0.0",lifespan=lifespan,
            docs_url=None if s.is_production else "/docs",redoc_url=None)
app.add_middleware(CORSMiddleware,allow_origins=s.cors_origin_list,allow_credentials=False,
                   allow_methods=["GET"],allow_headers=["Content-Type"])
@app.middleware("http")
async def security_headers(request:Request,call_next):
    r=await call_next(request)
    r.headers["X-Content-Type-Options"]="nosniff"; r.headers["X-Frame-Options"]="SAMEORIGIN"
    r.headers["Referrer-Policy"]="strict-origin-when-cross-origin"
    return r
app.include_router(router)
app.mount("/static",StaticFiles(directory=Path(__file__).parent/"static"),name="static")
@app.get("/",response_class=HTMLResponse)
@app.get("/dashboard",response_class=HTMLResponse)
def dashboard_page(db:Session=Depends(get_db)):
    return HTMLResponse(render_dashboard(build_dashboard(db)),
                        headers={"Cache-Control":"public, max-age=900"})
