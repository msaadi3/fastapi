from fastapi import FastAPI
from app.routers import auth

def create_app() -> FastAPI:
    app = FastAPI(title="FastAPI JWT Auth", debug=True)

    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
    return app

app = create_app()
