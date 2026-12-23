from fastapi import FastAPI
from app.database import init_db
from app.routes.contracts import router as contracts_router
from app.routes.analysis import router as analysis_router
from app.routes import auth
from app.routes.chat import router as chat_router

app = FastAPI(
    title="Vakeel Contract API"
)

@app.on_event("startup")
async def startup_event():
    init_db()  # Initialize the database and create indexes



@app.get('/')
async def root():
    return {
        "app" : "Vakeel contract"
    }

app.include_router(contracts_router)
app.include_router(analysis_router)
app.include_router(auth.router)
app.include_router(chat_router)