import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from rate_limit import limiter
from routes import auth, health, predict

ALLOWED_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]

# /docs e /redoc carregam JS e CSS do jsdelivr, então precisam de uma CSP mais aberta.
CSP_API = "default-src 'none'; frame-ancestors 'none'"
CSP_DOCS = (
    "default-src 'none'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "img-src 'self' data: https://fastapi.tiangolo.com; connect-src 'self'; "
    "worker-src blob:; frame-ancestors 'none'"
)

app = FastAPI(title="Customer Support Ticket API", version="2.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Cache-Control"] = "no-store"
    docs = request.url.path in ("/docs", "/redoc")
    response.headers["Content-Security-Policy"] = CSP_DOCS if docs else CSP_API
    return response


app.include_router(health.router)
app.include_router(auth.router)
app.include_router(predict.router)


@app.get("/", include_in_schema=False)
def root():
    return {"docs": "/docs", "health": "/health"}
