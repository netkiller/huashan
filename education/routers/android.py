from datetime import datetime


try:
    from fastapi import APIRouter, Form
    from models.model import Android
    from routers import DataResponse
    from models import database
    import logging, uuid
except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/android", tags=["Android"])


@router.put(
    "/{android_id}/online",
    summary="设备注册",
    description=f"设备在线状态",
    # tags=["picture"],
)
async def online(android_id: str, data: dict):
    session = database.session()
    try:
        exist = (
            session.query(Android)
            .filter(
                Android.android_id == android_id,
            )
            .first()
        )
        logger.info(exist)
        if exist:
            update = (
                session.query(Android)
                .filter(Android.android_id == android_id)
                .update(
                    {Android.version: data["version"], Android.online: datetime.now()}
                )
            )
            session.commit()
            if update:
                response = DataResponse(True, "设备更新成功", data)
            else:
                response = DataResponse(False, "设备更新成功", data)
        else:
            android = Android()
            android.android_id = android_id
            if "mac" in data:
                android.mac = data["mac"]
            android.sn = data["sn"]
            android.version = data["version"]
            android.model = data["model"]
            session.add(android)
            session.commit()
            response = DataResponse(True, "设备首次注册", data)
    except Exception as e:
        session.rollback()
        logger.error(f"设备注册: {e}")
        response = DataResponse(False, f"设备注册出错: {repr(e)}", None)
    finally:
        session.close()

    return response
