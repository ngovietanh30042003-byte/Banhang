from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.declarative import declarative_base

from app.auth.auth_router import router as auth_router
from app.database import engine
from app.middleware.auth_middleware import verify_token_middleware
from app.routers import product_router, user_router
from app.routers.admin_router import admin_router

Base = declarative_base()

app = FastAPI(title="FastAPI + SQLAlchemy Example")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
        "http://127.0.0.1:5500", 
        "http://localhost:5500",
        "null"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add auth middleware
app.middleware("http")(verify_token_middleware)

# Include routers
app.include_router(admin_router)

# include router sau khi đăng ký middleware
app.include_router(auth_router)
app.include_router(user_router.router)
app.include_router(product_router.router)

# Sarver static file
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.on_event("startup")
async def startup_event():
    # Create the database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/")
async def read_root():
    return {"message": " FastAPI Async w    ith SQLAlchemy is running!"}
