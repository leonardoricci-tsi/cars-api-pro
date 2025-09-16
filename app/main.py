# app/main.py (versão corrigida)

import os
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from prometheus_fastapi_instrumentator import Instrumentator

from app.db import init_db
from app.routers import cars_v1
from app.routers import cars_nosql_v1

load_dotenv()
APP_NAME = os.getenv("APP_NAME", "Cars API Pro")
allowed_origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()]

app = FastAPI(title=APP_NAME, version="1.0.0")

# 🔹 Prometheus: instrumentar/expôr ANTES de o app iniciar
instrumentator = Instrumentator()
instrumentator.instrument(app)
instrumentator.expose(app, endpoint="/metrics")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Problem+JSON
@app.exception_handler(HTTPException)
def http_exc_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        media_type="application/problem+json",
        content={
            "type": "about:blank",
            "title": "HTTP Error",
            "status": exc.status_code,
            "detail": exc.detail,
            "instance": str(request.url),
        },
    )

# Startup
@app.on_event("startup")
def on_startup():
    init_db()  

# Health endpoints
@app.get("/", tags=["health"], summary="Health simples")
def health():
    return {"status": "ok", "app": APP_NAME}

@app.get("/healthz", tags=["ops"], summary="Liveness probe")
def healthz():
    return {"ok": True}

@app.get("/readyz", tags=["ops"], summary="Readiness probe")
def readyz():
    return {"db": "ok"}

# Rotas v1
app.include_router(cars_v1.router)
app.include_router(cars_nosql_v1.router) 
