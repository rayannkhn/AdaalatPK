from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import cases, rti, politicians, subscriptions, feedback

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AdaaltPK API",
    description="عدالت — Justice That Doesn't Forget. Public justice accountability platform for Pakistan.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cases.router, prefix="/api/cases", tags=["cases"])
app.include_router(rti.router, prefix="/api/rti", tags=["rti"])
app.include_router(politicians.router, prefix="/api/politicians", tags=["politicians"])
app.include_router(subscriptions.router, prefix="/api/subscriptions", tags=["subscriptions"])
app.include_router(feedback.router, prefix="/api/feedback", tags=["feedback"])


@app.on_event("startup")
def startup():
    from app.seed import seed_database
    seed_database()


@app.get("/api/health")
def health_check():
    return {"status": "ok", "version": "0.1.0"}
