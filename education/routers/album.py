from fastapi import APIRouter, Depends, Form

from sqlalchemy import and_, func
from sqlalchemy import exists
from models import database
from routers import DataResponse
from models.model import Member, Picture, PictureFavorites, PictureLike
import logging

router = APIRouter(
    prefix="/album", tags=["Album"], responses={404: {"description": "404 Not Found"}}
)

logger = logging.getLogger(__name__)


@router.get("/")
async def read_all_users():
    session = database.session()
    data = session.query(Member).all()
    # return Response(data, 200, "All User retrieved successfully.", False)
    return data


# @router.get(
#     "/{android_id}/picture/statistics",
#     summary="图片数据统计",
#     description="数量，最大值，最小值",
#     tags=["Picture"],
# )
# async def picture_statistics(android_id: str):
#     # return android_id
#     session = database.session()

#     try:
#         count, min, max = (
#             session.query(
#                 func.count().label("count"),
#                 func.min(Picture.id).label("min"),
#                 func.max(Picture.id).label("max"),
#             )
#             .filter(Picture.android_id == android_id)
#             .one()
#         )
#         data = {"count": count, "min": min, "max": max}
#         logger.debug(data)
#         response = Response(True, "查询成功", data)
#         # ,
#     except Exception as e:
#         logger.error(e)
#         response = Response(False, e, None)
#     finally:
#         session.close()

#     if response:
#         return response
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.post("/{android_id}/picture/create", tags=["Picture"])
# async def picture_create(
#     android_id: str,
#     session_id: str = Form(),
#     thumbnail: str = Form(),
#     image: str = Form(),
# ) -> dict:
#     session = database.session()
#     # session: Session = Depends(session())

#     picture = Picture()
#     picture.android_id = android_id
#     picture.session = session_id
#     picture.thumbnail = thumbnail
#     picture.image = image
#     picture.prompt = ""
#     picture.story = ""
#     # print(picture.__str__)

#     session.add(picture)
#     session.commit()
#     session.close()

#     return Response(True, None, {})


# @router.delete("/{android_id}/picture/delete/{id}", tags=["Picture"])
# def picture_delete(android_id: str, id: int):
#     session = database.session()
#     data = (
#         session.query(Picture)
#         .filter(and_(Picture.id == id, Picture.android_id == android_id))
#         .delete()
#     )
#     session.commit()
#     session.close()
#     return Response(True, "删除数据", data)


# @router.put("/{android_id}/picture/update/{id}", tags=["Picture"])
# def picture_update(android_id: str, id: int):
#     return {"message": "we are adding strings"}


# @router.get(
#     "/{android_id}/picture/latest",
#     summary="最后一张",
#     description=f"最后一次生成的图片",
#     tags=["Picture"],
# )
# async def picture_latest(android_id: str):
#     session = database.session()
#     data = {}
#     try:
#         data = (
#             session.query(Picture)
#             .filter(Picture.android_id == android_id)
#             .order_by(Picture.id.desc())
#             .first()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()

#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/list", summary="轮播列表", description="空闲轮播列表", tags=["Picture"]
# )
# async def picture_list_loop(android_id: str):
#     session = database.session()
#     data = []
#     try:
#         results = (
#             session.query(Picture.image.label("image"))
#             .filter(Picture.android_id == android_id)
#             .all()
#         )
#         data = [url[0] for url in results]
#         logger.debug(data)
#     except Exception as e:
#         print("图片列表出错:", e)
#         return Response(False, repr(e), data)
#     finally:
#         session.close()
#     return Response(True, "", data)


# @router.get(
#     "/{android_id}/picture/list/{page}",
#     summary="我的内容",
#     description="分页列出所有内容，每页9张图",
#     tags=["Picture"],
# )
# async def picture_list(android_id: str, page: int):
#     session = database.session()
#     data = None
#     try:
#         data = (
#             session.query(Picture)
#             .filter(Picture.android_id == android_id)
#             .limit(9)
#             .offset(page)
#             .all()
#         )
#     except Exception as e:
#         print("图片列表出错:", e)
#         return Response(False, repr(e), data)
#     finally:
#         session.close()
#     return Response(True, "", data)


# @router.get(
#     "/{android_id}/picture/{id}",
#     summary="查询图片",
#     description=f"通过ID查询图片",
#     tags=["Picture"],
# )
# async def getpicutre(android_id: str, id: int):
#     session = database.session()
#     data = {}
#     try:
#         data = (
#             session.query(Picture)
#             .filter(Picture.android_id == android_id, Picture.id == id)
#             .one()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()

#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/{id}/next",
#     summary="下一张",
#     description=f"相册翻页，下一张",
#     tags=["Picture"],
# )
# # @cache()
# async def picture_next(android_id: str, id: int):
#     session = database.session()
#     try:
#         data = (
#             session.query(Picture)
#             .filter(and_(Picture.android_id == android_id, Picture.id > id))
#             .first()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()

#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/{id}/previous",
#     summary="上一张",
#     description="相册翻页，上一张",
#     tags=["Picture"],
# )
# # @cache()
# async def picture_previous(android_id: str, id: int):
#     session = database.session()
#     try:
#         data = (
#             session.query(Picture)
#             .filter(Picture.android_id == android_id, Picture.id < id)
#             .order_by(Picture.id.desc())
#             .first()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()
#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/share/list/{page}",
#     summary="共享内容",
#     description="列出所有共享的内容",
#     tags=["Share"],
# )
# async def picture_share_list(android_id: str, page: int):
#     data = []
#     session = database.session()
#     try:
#         data = (
#             session.query(Picture)
#             .filter(Picture.android_id != android_id, Picture.share == True)
#             .limit(9)
#             .offset(page)
#             .all()
#         )
#     finally:
#         session.close()

#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/share/{id}/next",
#     summary="下一张",
#     description=f"相册翻页，下一张",
#     tags=["Share"],
# )
# # @cache()
# async def picture_share_next(android_id: str, id: int):
#     session = database.session()
#     try:
#         data = (
#             session.query(Picture)
#             .filter(
#                 and_(
#                     Picture.android_id != android_id,
#                     Picture.id > id,
#                     Picture.share == True,
#                 )
#             )
#             .first()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()
#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/share/{id}/previous",
#     summary="上一张",
#     description=f"相册翻页，上一张",
#     tags=["Share"],
# )
# # @cache()
# async def picture_share_previous(android_id: str, id: int):
#     session = database.session()
#     try:
#         data = (
#             session.query(Picture)
#             .filter(
#                 Picture.android_id != android_id, Picture.id < id, Picture.share == True
#             )
#             .order_by(Picture.id.desc())
#             .first()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()
#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/share/latest",
#     summary="共享内容最后一张",
#     description=f"最后一次生成的图片",
#     tags=["Share"],
# )
# async def picutre_share_latest(android_id: str):
#     session = database.session()
#     data = {}
#     try:
#         data = (
#             session.query(Picture)
#             .filter(Picture.android_id != android_id, Picture.share == True)
#             .order_by(Picture.id.desc())
#             .first()
#         )
#     except Exception as e:
#         return Response(False, e, None)
#     finally:
#         session.close()

#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/share/count",
#     summary="共享作品统计",
#     description="共享作品数量",
#     tags=["Share"],
# )
# async def picture_statistics(android_id: str):
#     session = database.session()
#     count = 0
#     try:
#         count = (
#             session.query(Picture)
#             .filter(Picture.android_id != android_id, Picture.share == True)
#             .count()
#         )
#         # data = {"count": count}
#         # logger.debug(data)
#     except Exception as e:
#         logger.error(e)
#         response = Response(False, e, None)
#     finally:
#         session.close()

#     response = Response(True, "共享作品数量", count)
#     return response


# @router.put(
#     "/{android_id}/picture/like/{picture_id}",
#     summary="图片点赞",
#     description=f"",
#     tags=["Share"],
# )
# async def picutre_like(android_id: str, picture_id: int):
#     session = database.session()
#     try:
#         exist = (
#             session.query(PictureLike)
#             .filter(
#                 PictureLike.android_id == android_id,
#                 PictureLike.picture_id == picture_id,
#             )
#             .count()
#         )

#         if exist:
#             # session.query(PictureLike).filter(
#             #     PictureLike.android_id == android_id,
#             #     PictureLike.picture_id == picture_id,
#             # ).delete()
#             # session.commit()

#             response = Response(status=False, msg="请勿重复点赞", data=None)
#         else:
#             pictureLike = PictureLike()
#             pictureLike.android_id = android_id
#             pictureLike.picture_id = picture_id
#             session.add(pictureLike)
#             session.commit()

#             count = (
#                 session.query(PictureLike)
#                 .filter(PictureLike.picture_id == picture_id)
#                 .count()
#             )

#             update = (
#                 session.query(Picture)
#                 .filter(
#                     Picture.android_id != android_id,
#                     Picture.share == True,
#                     Picture.id == picture_id,
#                 )
#                 .update({Picture.like: count})
#             )
#             session.commit()

#             if update:
#                 response = Response(status=True, msg="点赞数更新成功", data=count)
#             else:
#                 response = Response(
#                     False,
#                     f"点赞失败，不能给自己点赞 Android: {android_id}, ID: {picture_id}",
#                     None,
#                 )
#     except Exception as e:
#         session.rollback()
#         response = Response(False, e, None)
#     finally:
#         session.close()
#     return response


# @router.put(
#     "/{android_id}/picture/unlike/{picture_id}",
#     summary="取消点赞",
#     description=f"",
#     tags=["Share"],
# )
# async def picutre_unlike(android_id: str, picture_id: int):
#     session = database.session()
#     try:
#         exist = (
#             session.query(PictureLike)
#             .filter(
#                 PictureLike.android_id == android_id,
#                 PictureLike.picture_id == picture_id,
#             )
#             .count()
#         )

#         if exist:
#             session.query(PictureLike).filter(
#                 PictureLike.android_id == android_id,
#                 PictureLike.picture_id == picture_id,
#             ).delete()
#             session.commit()

#             count = (
#                 session.query(PictureLike)
#                 .filter(PictureLike.picture_id == picture_id)
#                 .count()
#             )

#             update = (
#                 session.query(Picture)
#                 .filter(
#                     Picture.android_id != android_id,
#                     Picture.share == True,
#                     Picture.id == picture_id,
#                 )
#                 .update({Picture.like: count})
#             )
#             session.commit()

#             if update:
#                 response = Response(status=True, msg="取消点赞数成功", data=count)
#             else:
#                 response = Response(
#                     False,
#                     f"点赞失败，不能给自己点赞 Android: {android_id}, ID: {picture_id}",
#                     None,
#                 )
#         else:
#             response = Response(status=False, msg="请勿重复操作", data=None)

#     except Exception as e:
#         session.rollback()
#         response = Response(False, e, None)
#     finally:
#         session.close()
#     return response


# @router.put(
#     "/{android_id}/picture/favorites/{picture_id}",
#     summary="图片收藏",
#     description=f"",
#     tags=["Share"],
# )
# async def picutre_favorites(android_id: str, picture_id: int):
#     session = database.session()
#     try:
#         exist = (
#             session.query(PictureFavorites)
#             .filter(
#                 PictureFavorites.android_id == android_id,
#                 PictureFavorites.picture_id == picture_id,
#             )
#             .count()
#         )

#         if exist:
#             response = Response(status=False, msg="请勿重复收藏", data=None)
#         else:
#             pictureLike = PictureFavorites()
#             pictureLike.android_id = android_id
#             pictureLike.picture_id = picture_id
#             session.add(pictureLike)
#             session.commit()

#             count = (
#                 session.query(PictureFavorites)
#                 .filter(PictureFavorites.picture_id == picture_id)
#                 .count()
#             )

#             update = (
#                 session.query(Picture)
#                 .filter(
#                     Picture.android_id != android_id,
#                     Picture.share == True,
#                     Picture.id == picture_id,
#                 )
#                 .update({Picture.favorites: count})
#             )
#             session.commit()

#             if update:
#                 response = Response(status=True, msg="收藏成功", data=count)
#             else:
#                 response = Response(
#                     False,
#                     f"收藏失败，不能收藏自己的作品 Android: {android_id}, ID: {picture_id}",
#                     None,
#                 )
#     except Exception as e:
#         session.rollback()
#         response = Response(False, e, None)
#     finally:
#         session.close()
#     return response


# @router.put(
#     "/{android_id}/picture/unfavorites/{picture_id}",
#     summary="取消收藏",
#     description=f"",
#     tags=["Share"],
# )
# async def picutre_unfavorites(android_id: str, picture_id: int):
#     session = database.session()
#     try:
#         exist = (
#             session.query(PictureFavorites)
#             .filter(
#                 PictureFavorites.android_id == android_id,
#                 PictureFavorites.picture_id == picture_id,
#             )
#             .count()
#         )

#         if exist:
#             session.query(PictureFavorites).filter(
#                 PictureFavorites.android_id == android_id,
#                 PictureFavorites.picture_id == picture_id,
#             ).delete()
#             session.commit()

#             count = (
#                 session.query(PictureFavorites)
#                 .filter(PictureFavorites.picture_id == picture_id)
#                 .count()
#             )

#             update = (
#                 session.query(Picture)
#                 .filter(
#                     Picture.android_id != android_id,
#                     Picture.share == True,
#                     Picture.id == picture_id,
#                 )
#                 .update({Picture.favorites: count})
#             )
#             session.commit()

#             if update:
#                 response = Response(status=True, msg="收藏成功", data=count)
#             else:
#                 response = Response(
#                     False,
#                     f"收藏失败，不能收藏自己的作品 Android: {android_id}, ID: {picture_id}",
#                     None,
#                 )

#         else:
#             response = Response(status=False, msg="请勿重复取消收藏", data=None)
#     except Exception as e:
#         session.rollback()
#         response = Response(False, e, None)
#     finally:
#         session.close()
#     return response


# @router.get(
#     "/{android_id}/picture/{picture_id}/click",
#     summary="点击状态",
#     description=f"获得点赞、收藏状态",
#     tags=["Share"],
# )
# async def picutre_stats(android_id: str, picture_id: int):
#     session = database.session()
#     try:
#         like = session.query(
#             exists().where(
#                 PictureLike.android_id == android_id,
#                 PictureLike.picture_id == picture_id,
#             )
#         ).scalar()

#         favorites = session.query(
#             exists().where(
#                 PictureFavorites.android_id == android_id,
#                 PictureFavorites.picture_id == picture_id,
#             )
#         ).scalar()
#         data = {"like": like, "favorites": favorites}
#         response = Response(status=True, msg="点赞|收藏", data=data)
#     except Exception as e:
#         response = Response(False, e, None)
#     finally:
#         session.close()
#     return response


# @router.get(
#     "/{android_id}/picture/favorites/{id}/next",
#     summary="下一张",
#     description=f"相册翻页，下一张",
#     tags=["Favorites"],
# )
# # @cache()
# async def picture_favorites_next(android_id: str, id: int):
#     session = database.session()
#     try:
#         data = (
#             session.query(Picture)
#             .join(PictureFavorites, Picture.id == PictureFavorites.picture_id)
#             .filter(
#                 and_(
#                     Picture.android_id != android_id,
#                     Picture.id > id,
#                     Picture.share == True,
#                 )
#             )
#             .first()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()
#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/favorites/{id}/previous",
#     summary="上一张",
#     description=f"相册翻页，上一张",
#     tags=["Favorites"],
# )
# # @cache()
# async def picture_favorites_previous(android_id: str, id: int):
#     session = database.session()
#     try:
#         data = (
#             session.query(Picture)
#             .join(PictureFavorites, Picture.id == PictureFavorites.picture_id)
#             .filter(
#                 Picture.android_id != android_id, Picture.id < id, Picture.share == True
#             )
#             .order_by(Picture.id.desc())
#             .first()
#         )
#     except Exception as e:
#         # self.log.error(e)
#         return Response(False, e, None)
#     finally:
#         session.close()
#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)


# @router.get(
#     "/{android_id}/picture/favorites/latest",
#     summary="共享内容最后一张",
#     description=f"最后一次生成的图片",
#     tags=["Favorites"],
# )
# async def picutre_favorites_latest(android_id: str):
#     session = database.session()
#     data = {}
#     try:
#         data = (
#             session.query(Picture)
#             .join(PictureFavorites, Picture.id == PictureFavorites.picture_id)
#             .filter(Picture.android_id != android_id, Picture.share == True)
#             .order_by(Picture.id.desc())
#             .first()
#         )
#     except Exception as e:
#         return Response(False, e, None)
#     finally:
#         session.close()

#     if data:
#         return Response(True, "查询成功", data)
#     else:
#         return Response(False, "没有查询到数据", data)
