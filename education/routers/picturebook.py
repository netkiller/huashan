try:
    from fastapi import APIRouter, Form
    from models.model import PictureBook, PictureBookHasPicture, Picture
    from services.baidu import Baidu
    from services.smartsuperv import SmartSuperV
    from services.mqtt import Mqtt
    from routers import DataResponse
    from models import database
    import logging, httpx, os, sys
    from fastapi.responses import JSONResponse
    from fastapi.encoders import jsonable_encoder
    from sqlalchemy.orm import load_only

except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/picturebook", tags=["Picture Book"])


@router.post(
    "/{android_id}/create",
    summary="创建绘本",
    description=f"创建绘本",
    tags=["后台管理"],
)
async def create():
    # session: Session = Depends(session())
    session = database.session()
    try:
        pictureBook = PictureBook()
        pictureBook.title = title
        pictureBook.author = author
        pictureBook.cover = cover
        pictureBook.description = description
        pictureBook.copyright = ""
        pictureBook.story = ""
        # print(picture.__str__)

        session.add(pictureBook)
        session.commit()
        session.close()
    except Exception as e:
        logger.error(f"生成图片: {e}")
    finally:
        session.close()
    return DataResponse(True, None, {})


@router.get(
    "/{android_id}/count",
    summary="绘本作品数量",
    description="绘本作品数量",
    # tags=["Android"],
)
async def count():
    session = database.session()
    count = 0
    try:
        count = session.query(PictureBook).filter(PictureBook.shelves == True).count()
        # logger.debug(data)
    except Exception as e:
        logger.error(e)
        response = DataResponse(False, e, None)
    finally:
        session.close()

    response = DataResponse(True, "绘本数量", count)
    return response


@router.get(
    "/{android_id}/list",
    summary="绘本作品列表",
    description="绘本作品数量",
    # tags=["Android"],
)
async def list():
    session = database.session()
    data = None
    try:
        data = (
            session.query(PictureBook).filter(PictureBook.shelves == True)
            # .limit(9)
            # .offset(page)
            .all()
        )
    except Exception as e:
        print("图片列表出错:", e)
        return DataResponse(False, repr(e), data)
    finally:
        session.close()
    return DataResponse(True, "绘本作品列表", data)


@router.get(
    "/{android_id}/open/{id}",
    summary="打开绘本",
    description="开始阅读绘本作品",
)
async def open(id: int):
    session = database.session()
    book = {}
    try:
        book["book"] = session.query(PictureBook).filter(PictureBook.id == id).first()
        book["story"] = (
            session.query(Picture)
            .join(PictureBookHasPicture, Picture.id == PictureBookHasPicture.picture_id)
            .filter(PictureBookHasPicture.picture_book_id == id)
            .options(load_only(Picture.image, Picture.story))
            .all()
        )
        if book["book"]:
            response = DataResponse(True, "打开绘本", jsonable_encoder(book))
        else:
            response = DataResponse(False, "打开绘本没有数据", None)
    except Exception as e:
        response = DataResponse(False, e, None)
        logger.error(response)
    finally:
        session.close()
    logger.info(response)
    return JSONResponse(content=response)


@router.get(
    "/{android_id}/sequence/{sequence}",
    summary="打开绘本",
    description="开始阅读绘本作品",
)
async def page(sequence: int, size: int = 1):
    session = database.session()
    book = {}
    try:
        data = session.query(PictureBook).limit(size).offset(sequence).first()
        if data:
            book["book"] = data
            book["story"] = (
                session.query(Picture)
                .join(
                    PictureBookHasPicture,
                    Picture.id == PictureBookHasPicture.picture_id,
                )
                .filter(PictureBookHasPicture.picture_book_id == data.id)
                .options(load_only(Picture.image, Picture.story))
                .all()
            )
            if book["story"]:
                book["count"] = session.query(PictureBook).count()
                response = DataResponse(True, "打开绘本", jsonable_encoder(book))
            else:
                response = DataResponse(False, "打开绘本没有数据", None)
    except Exception as e:
        response = DataResponse(False, e, None)
        logger.error(response)
    finally:
        session.close()
    logger.info(response)
    return JSONResponse(content=response)
