from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ConfigDict
from geojson_pydantic import Feature, FeatureCollection, LineString
from dotenv import load_dotenv
import uvicorn, os, httpx
from typing import Any

load_dotenv()
API_KEY = os.getenv("API_KEY")

origins = ["http://127.0.0.1:8080"]

app = FastAPI(title="Talon Trace Online Route Navigation Proxy Server")

app.add_middleware(CORSMiddleware, allow_origins=origins)


class ORSFeature(Feature[LineString, dict[str, Any]]):
    model_config = ConfigDict(extra="allow")


class ORSFeatureCollection(FeatureCollection[ORSFeature]):
    model_config = ConfigDict(extra="allow")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/get_route", response_model=ORSFeatureCollection)
def get_route(
    start_coordinates: str, end_coordinates: str, profile: str
) -> ORSFeatureCollection | dict:
    try:
        response = httpx.get(
            f"https://api.heigit.org/openrouteservice/v2/directions/{profile}?api_key={API_KEY}&start={start_coordinates}&end={end_coordinates}"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error": "An error  occurred at the server level",
            },
        )
    except httpx.NetworkError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"success": False, "error": "Check your network connection"},
        )
    except httpx.ReadTimeout:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": "Request timeout, refresh and try again",
            },
        )
    if response.status_code == 200:
      return response.json()
    elif response.status_code == 400:
      raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail={
          "success": False,
          "error": "Incorrect Request, request cannot be processed"
        }
      )
    elif response.status_code == 404:
      raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
          "success": False,
          "error": "An element is not found"
        }
      )

    elif response.status_code == 405:
      raise HTTPException(
        status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
        detail={
          "success": False,
          "error": "The specified HTTP method is not supported"
        }
      )
    elif response.status_code == 413:
      raise HTTPException(
        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        detail={
          "success": False,
          "error": "Request data exceeds capacity limit"
        }
      )
    elif response.status_code == 500:
      raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail={
          "success": False,
          "error": "An internal server error occurerd "
        }
      )
    elif response.status_code == 501:
      raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail={
          "success": False,
          "error": "Action or functionality not supported"
        }
      )
    elif response.status_code == 503:
      raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail={
          "success": False,
          "error": "Server not available due to system overload or maintenance"
        }
      )
    


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
