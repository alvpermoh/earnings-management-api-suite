from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger("rapidapi_core")

def add_defensive_error_handling(app: FastAPI):
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Caught unhandled exception: {exc}")
        # Return 400 Bad Request to protect the API's Health Score on RapidAPI
        return JSONResponse(
            status_code=400,
            content={"error": "An error occurred processing the request.", "details": str(exc)},
        )
