from multiprocessing import allow_connection_pickling
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ConfigDict
from geojson_pydantic import Feature, FeatureCollection, LineString
from dotenv import load_dotenv
import uvicorn, os, httpx
from typing import Any

load_dotenv()
API_KEY = os.getenv("API_KEY")

origins = [
    "http://localhost",
    "http://localhost:8080",
]

app = FastAPI(title="Talon Trace Online Route Navigation Proxy Server")

app.add_middleware(
  CORSMiddleware,
  allow_origins = origins
)


class ORSFeature(Feature[LineString, dict[str, Any]]):
  model_config = ConfigDict(extra="allow")

class ORSFeatureCollection(FeatureCollection[ORSFeature]):
  model_config = ConfigDict(extra="allow")

@app.get("/health")
def health() -> dict[str, str]:
  return {"status": "ok"}


@app.get("/get_route", response_model=ORSFeatureCollection)
def get_route(start_coordinates: str, end_coordinates: str, profile:str) -> ORSFeatureCollection:
  response = httpx.get(f"https://api.heigit.org/openrouteservice/v2/directions/driving-car?api_key={API_KEY}&start={start_coordinates}&end={end_coordinates}")
  return response.json()




if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)




# https://api.heigit.org/openrouteservice/v2/directions/driving-car?api_key=eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjE5ZjhkZTQ4OTQxYTRkZGNiNmFlZTBmZjJmMWJjOTUzIiwiaCI6Im11cm11cjY0In0=&start=8.681495,49.41461&end=8.687872,49.420318