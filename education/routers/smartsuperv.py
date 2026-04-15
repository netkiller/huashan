from fastapi import APIRouter,Form
from services.smartsuperv import SmartSuperV

router = APIRouter(prefix="/smartsuperv", tags=["smartsuperv"])
smartsuperv = SmartSuperV()
@router.post("/upload", summary="上传2D图片", description=f"2Dto3D 生成图片", tags=["smartsuperv"])
async def upload(url: str = Form()):
    return smartsuperv.uploadFromUrl(url)


@router.post("/notification", summary="转制结果通知", description=f"2Dto3D 生成图片", tags=["smartsuperv"])
async def notification(json: dict):
    return smartsuperv.notification(json)


@router.post("/progress", summary="转制进度通知", description=f"2Dto3D 生成图片", tags=["smartsuperv"])
async def progress(json: dict):
    return smartsuperv.progress(json)


@router.post("/status", summary="转制状态通知", description=f"2Dto3D 生成图片", tags=["smartsuperv"])
async def status(json: dict):
    return smartsuperv.status(json)