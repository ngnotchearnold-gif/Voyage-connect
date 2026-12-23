from fastapi import FastAPI
from schema import userSignupRequest,UserResponse 
app = FastAPI(title="Voyage connects API", version="0.1.0")
@app.get("/")
def root():
    return {"message":"Voyage connects API is running" }