from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "AutoForm Builder Backend Running"}