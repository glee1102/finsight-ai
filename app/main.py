from fastapi import FastAPI
from app.api.router import router

app = FastAPI()

@app.get("/")
def read_root():
    return {"welcome_message": "Welcome to FinSightAI"}

app.include_router(router)