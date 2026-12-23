from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import uvicorn, os, httpx

load_dotenv()
API_KEY = os.getenv("API_KEY")

app = FastAPI(title="Talon Trace Online Route Navigation Proxy Server")

class TempName(BaseModel):
  pass


@app.get("/health")
def health() -> dict:
  return {"status": "ok"}




if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)