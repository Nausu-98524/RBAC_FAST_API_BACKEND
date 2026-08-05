

from fastapi import APIRouter


router = APIRouter()



@router.get("/", tags=["Permission Master"])
async def read_root():
    return {"message": "Welcome to the Permission Master API!"}
