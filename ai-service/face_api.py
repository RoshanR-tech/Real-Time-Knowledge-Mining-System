
from fastapi import APIRouter, File, HTTPException, UploadFile

from face_auth import extract_face_embedding

router = APIRouter(
    prefix="/face",
    tags=["Face Authentication"]
)

MAX_IMAGE_SIZE = 5 * 1024 * 1024


@router.post("/extract")
async def extract_face(image: UploadFile = File(...)):
    if image.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPEG or PNG image."
        )

    image_bytes = await image.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image must be smaller than 5 MB."
        )

    try:
        embedding = extract_face_embedding(image_bytes)

        return {
            "success": True,
            "embedding": embedding,
            "message": "Face embedding extracted successfully."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
