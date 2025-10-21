from fastapi import FastAPI

app = FastAPI(title="health_care_check")

@app.get("/")
def root():
    return {"status": "ok"}
