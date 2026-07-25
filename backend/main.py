from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1 import router as api_router

# Import all models to register them
import app.models.user
import app.models.venue
import app.models.sector
import app.models.event
import app.models.seat
import app.models.order

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BiletCell API",
    description="""
## 🎫 BiletCell — Etkinlik Biletleme Platformu

Turkcell CodeNight 2026 — RESTful API

### Özellikler
- 🔐 JWT + Refresh Token kimlik doğrulama  
- 👥 Rol tabanlı yetkilendirme (Müşteri / Organizatör / Admin)
- 🎭 Etkinlik keşfi ve filtreleme
- 💺 İnteraktif koltuk haritası ve geçici kilit (5 dk)
- 📱 Paycell ödeme simülasyonu
- 🎟️ QR kodlu dijital bilet
- 📊 Organizatör satış analitiği
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    contact={"name": "BiletCell Team", "email": "info@biletcell.com"},
    license_info={"name": "MIT"},
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"success": False, "detail": "Geçersiz istek verisi", "errors": exc.errors()}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"success": False, "detail": "Sunucu hatası", "message": str(exc)}
    )

# Include all routes
app.include_router(api_router)

@app.get("/", tags=["Health"])
def root():
    return {
        "service": "BiletCell API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "message": "🎫 BiletCell — Kodla biletini kes!"
    }

@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy", "service": "biletcell-api"}
