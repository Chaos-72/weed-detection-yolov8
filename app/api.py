import asyncio
import logging
import traceback
import os
from typing import List, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

# input image size validation
from io import BytesIO
from PIL import Image, UnidentifiedImageError 


APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
IS_PRODUCTION = APP_ENV == "production"
logger = logging.getLogger("app.api")

from app import model as model_module

# logger.setLevel(logging.DEBUG)
# handler = logging.StreamHandler()
# logger.addHandler(handler)

# Input file size validation
MAX_FILE_SIZE = 10 * 1024 * 1024

MAX_IMAGE_PIXELS = 25_000_000  # 25 megapixels
MAX_IMAGE_DIMENSION = 10_000   # Maximum width or height

SUPPORTED_FILE_FORMAT = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}

app = FastAPI(
    title="Weeds Detection API",
    docs_url=None if IS_PRODUCTION else "/docs",
    redoc_url=None if IS_PRODUCTION else "/redoc",
    openapi_url=None if IS_PRODUCTION else "/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173',  # Development
                    'http://localhost:4173'], # Production
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


class DetectionItem(BaseModel):
    bbox: List[int] = Field(..., description="Bounding box [xmin, ymin, xmax, ymax]")
    class_id: int = Field(..., description="Detect class index")
    class_name: str = Field(..., description="Detected class name")
    confidence: float = Field(..., description="Detection confidence score")


class DetectResponse(BaseModel):
    filename: str
    content_type: str
    threshold: float
    detections: List[DetectionItem]
    annotated_image_base64: Optional[str] = Field(None, description="Base64-encoded JPEG image with detections drawn on the original frame")

@app.get("/")
def read_root():
    return {"Hellow": "World"}

@app.get("/health")
def health()-> dict:
    # Basic health: model loaded?
    ok = (
        model_module.model is not None
        and model_module._model_load_error is None  
    )

    if not ok:
        raise HTTPException(
            status_code=503,
            detail="Model is not Ready."
        )
    
    return {
        "status": "ok" if ok else "error",
        "model_loaded": ok
    }


# Allow debug only in development and disabled in production


if not IS_PRODUCTION:

    @app.get("/debug")
    def debug_info() -> dict:
        """
        Helpful debug endpoint to quickly see model state.
        Do not expose this in a production environment without acces control.
        """

        info = {
            "model_path": str(model_module.MODEL_PATH),
            "model_loaded": model_module.model is not None,
            "model_load_error": str(model_module._model_load_error) if model_module._model_load_error else None,
            "lables_count": len(model_module.labels) if hasattr(model_module, "labels") else 0,
        }

        return info


def validate_image(file_bytes: bytes) -> str:
    """
    Validate the actual uploaded image format and integrity.

    Return the verfied MIME type.
    """
    try:
        # First pass: identify the format and verify the file structure
        with Image.open(BytesIO(file_bytes)) as image:
            image_format = image.format

            if image_format not in SUPPORTED_FILE_FORMAT:
                raise HTTPException(
                    status_code=415,
                    detail="Only JPEG, PNG, WEBP images are supported."
                )

            width, height = image.size

            # Validate indivisual dimension

            if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
                raise HTTPException(
                    status_code=413,
                    detail="Image width or height is exceeds the allowed limit."
                )

            # Validate total pixel count
            if width * height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=413,
                    detail="Image resolution exceeds the maximum allowed 25 megpixels."
                )

            # Verify image structure
            image.verify()
            
        # Second pass: fully decode the image
        with Image.open(BytesIO(file_bytes)) as image:
            image.load()

        return SUPPORTED_FILE_FORMAT[image_format]
    
    except HTTPException:
        raise

    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        logger.warning("Image decomposition limit exceeded: %s", exc)

        raise HTTPException(
            status_code=413,
            detail="Image dimensions exceed the allowed processing limit."
        ) from exc
        

    except Exception as exc:
        logger.warning("Invalid or curropted image uploaded: %s", exc)

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid or readable."
        ) from exc


    
@app.post("/detect-image")
async def detect_image(file: UploadFile = File(...), threshold: float = 0.5):
    """
    Accept an uploaded iamge file, run YOLO inference, and return detection plus a base64-encoded annotated JPEG image.
    """ 
    # validate threshold
    if threshold < 0.0 or threshold> 1.0:
        raise HTTPException(status_code=400, detail="threshold must be between 0.0 and 1.0")

# =============

    # # Validate content type
    # if not file.content_type or not file.content_type.startswith("image/"):
    #     raise HTTPException(status_code=400, detail="Only image uploads are supported")

    # # Read bytes
    # file_bytes = await file.read()
    # if not file_bytes:
    #     raise HTTPException(status_code=400, detail="Uploaded file is empty.")

# =============

# Updates

    # Read maximum allowed size + 1 byte

    file_bytes = await file.read(MAX_FILE_SIZE + 1)

    # Validate file size
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 10MB."
        )

    # Validate empty file 
    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # Validate actual image format and integrity
    verified_content_type = validate_image(file_bytes)
# ======

    # Run inference off the even loop
    try:
        # Use to_thread / run_in_executor to avoid the event loop
        result = await asyncio.to_thread(model_module.predict_from_bytes, file_bytes, threshold, True)

        # Defensive check - ensure result is the expected tuple
        if result is None:
            logger.error("predict_from_bytes returned None unexpectedly.")
            raise HTTPException(status_code=500, detail="Inference returned no result - check server logs.")

        try:
            detections, annotated_image_base64 = result
        except Exception as exc_unpack:
            logger.exception("Failed to unpack inference result.")
            raise HTTPException(status_code=500, detail=f"Malformed inteference result : {exc_unpack}")

    except ValueError as ve:
        # Bad input (image decoding)
        logger.warning(f"ValueError during inference : {ve}")
        raise HTTPException(status_code=400, detail=str(ve))

    except RuntimeError as re:
        # Model or encoding errors
        logger.exception("RuntimeError during infernce.")
        raise HTTPException(status_code=400, detail=str(re))

    except HTTPException as exc:
        raise 

    except Exception as exc:
        # Catch-all: log traceback and return a generic 500 with brief message
        logger.exception("Unexpected exception in detect_image handler.")
        tb = traceback.format_exc()
        # For security do not return full traceback in response, but it is available in logs
        raise HTTPException(status_code=500, detail=f"Unexpected inference error: {exc}")

    # Build response
    response = {
        "filename": file.filename,
        "content_type": verified_content_type,
        "threshold": threshold,
        "detections": detections,
        "annotated_image_base64": annotated_image_base64,
    }

    return JSONResponse(content=response)

    

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.api:app", host="0.0.0.0", port=8000, log_level="info")




