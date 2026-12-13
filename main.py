from database import Base, engine
from models import User, Repository, History
from fastapi import FastAPI
from routes import router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Github Trending App")
app.include_router(router)