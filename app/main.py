from fastapi import FastAPI
from app.routers import items

app = FastAPI(title="Mon API")

app.include_router(items.router)

@app.get("/")
def root():
    return {"message": "API en ligne"}

@app.get("/health")
def health():
    return {"status": "ok"}