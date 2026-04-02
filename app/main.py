import logging
from fastapi import FastAPI,Request
from app.api.v1.router import api_router
from fastapi.responses import JSONResponse
from app.middleware.logging_middleware import LoggingMiddleware
from app.core.logging import setup_logging
from app.db.session import engine, Base
from fastapi import HTTPException
from app.middleware.rate_limiter import RateLimiterMiddleware


setup_logging()

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Finance Backend",     
    description="API for finance data processing and analytics", 
    version="0.1.0",                
    contact={
        "name": "Asutosh Sidhya",
        "url": "https://www.linkedin.com/in/asutoshsidhya8170/",
        "email": "sidhyaasutosh@gmail.com",
    },
    docs_url="/docs",                
    redoc_url="/redoc",               
    openapi_url="/openapi.json"       
)



app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimiterMiddleware)

app.include_router(api_router, prefix="/api/v1")

logger = logging.getLogger(__name__)

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail},
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "Unhandled error",
        extra={
            "path": request.url.path,
            "error": str(exc),
        },
    )

    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error"},
    )



@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/")
def root():
    return {"message": "API running 🚀"}