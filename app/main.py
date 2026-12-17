from fastapi import FastAPI

from app.api.payments import router as payment_router

app = FastAPI(
    title="National Payment DevSecOps Platform",
    description="Educational payment API with security-first development",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "National Payment API",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


app.include_router(payment_router)
