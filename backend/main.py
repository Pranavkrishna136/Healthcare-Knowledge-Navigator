from fastapi import FastAPI

app = FastAPI(
    title="Healthcare Knowledge Navigator",
    description="An AI-powered healthcare document knowledge assistant",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to Healthcare Knowledge Navigator!",
        "status": "Backend is running successfully"
    }