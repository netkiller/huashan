try:
    from fastapi import APIRouter, Form, Response
    from models.model import Picture
    from services.mqtt import Mqtt
    from models import database
    import qrcode, logging, io
    from models.model import Member, MemberHasAndroid
    from routers import DataResponse
except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

router = APIRouter(prefix="/member", tags=["member"])
logger = logging.getLogger(__name__)


@router.get("/{android_id}/create", summary="创建会员", description=f"创建会员，绑定安卓设备")
async def create():
    return {"status": True, "msg": "消息清理完毕"}


@router.get("/{android_id}/qrcode")
async def device_bind_qrcode(android_id: str, data: str, size: int = 20):
    try:
        data = f"{android_id}:{data}"
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=size,
            border=1,
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        out = io.BytesIO()
        img.save(out, "PNG")
        logger.info(f"QR Code: {data}")
        return Response(content=out.getvalue(), media_type="image/png")
    except Exception as e:
        logger.error(e)
        return None


@router.get(
    "/android/{android_id}",
    summary="通过设备查询会员信息",
    description=f"会员拥有多个设备",
    # tags=["Share"],
)
async def member(android_id: str):
    response = DataResponse(status=False, msg="会员信息", data=None)
    with database.session() as session:
        try:
            member = (
                session.query(Member)
                .join(MemberHasAndroid, Member.id == MemberHasAndroid.member_id)
                .filter(MemberHasAndroid.android_id == android_id)
                .first()
            )
            response = DataResponse(status=True, msg="会员信息", data=member)
        except Exception as e:
            response = DataResponse(False, e, None)

        logger.info(response)
    return response
