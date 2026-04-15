try:
    from fastapi import APIRouter, Form
    from models.model import Picture
    from services.baidu import Baidu
    from services.smartsuperv import SmartSuperV
    from services.stablediffusion import StableDiffusion
    from services.mqtt import Mqtt
    from routers import DataResponse
    from models import database
    import logging, httpx, os, sys

except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/story", tags=["story"])

mqtt = Mqtt()
baidu = Baidu()


@router.get(
    "/{android_id}/picture/clean",
    summary="生成图片",
    description=f"AIGC 生成图片",
    tags=["Mqtt"],
)
async def clean():
    mqtt.clean("album/3d/image")
    mqtt.clean("album/3d/progress")
    return {"status": True, "msg": "消息清理完毕"}


@router.post(
    "/{android_id}/picture/create",
    summary="生成图片",
    description=f"AIGC 生成图片",
    # tags=["picture"],
)
async def picture(
    android_id: str,
    sessionid: str = Form(),
    sentence: str = Form(),
    mock: str = Form(None),
):
    logger.info(
        f"Android: {android_id}, Session: {sessionid}, Sentence: {sentence}, Mock: {mock}"
    )
    if baidu.badwords(sentence):
        response = {
            "status": False,
            "msg": "小朋友对不起，问题太敏感了，我不能帮助你创作这种内容。",
            "image": None,
        }
    else:
        session = database.session()
        aigc = Baidu()
        # aigc = StableDiffusion()
        smartsuperv = SmartSuperV()
        try:
            createPicture(android_id, sessionid, sentence)
            if mock:
                if mock == "random":
                    mock = randomImage(prefix="https://img.aigcsst.com/test/")
                file = aigc.save(mock, f"{android_id}/mock", f"{sessionid}.png")
            else:
                file = aigc.picture(android_id, sessionid, sentence)
                logger.info(file)

            if file:
                imageurl = file["imageurl"]
                filepath = file["filepath"]
                updatePictureImage(android_id, sessionid, original=imageurl)
                smartsuperv.uploadBindSession(android_id, sessionid, filepath)

                response = {
                    "status": True,
                    "msg": "生成2D图像",
                    "image": imageurl,
                }
            else:
                response = {
                    "status": False,
                    "msg": "生成2D图像失败",
                    "image": None,
                }
                deletePicture(android_id, sessionid)
        except Exception as e:
            logger.error(f"生成图片: {e}")
            deletePicture(android_id, sessionid)
            response = {
                "status": False,
                "msg": repr(e),
                "image": None,
            }
        finally:
            session.close()
    logger.info(response)
    return response


@router.post(
    "/{android_id}/picture/aigc",
    summary="生成图片",
    description=f"AIGC 生成图片",
    # tags=["picture"],
)
async def pictureStableDiffusion(
    android_id: str,
    sessionid: str = Form(),
    sentence: str = Form(),
    model: str = Form(None),
    mock: str = Form(None),
):
    imageurl = None
    session = database.session()
    aigc = StableDiffusion()
    smartsuperv = SmartSuperV()
    try:
        createPicture(android_id, sessionid, sentence)
        if mock:
            file = aigc.save(mock, f"{android_id}/mock", f"{sessionid}.png")
        else:
            file = aigc.picture(android_id, sessionid, sentence)

        if file:
            # print(file)
            imageurl = file["imageurl"]
            filepath = file["filepath"]
            updatePictureImage(android_id, sessionid, original=imageurl)
            smartsuperv.uploadBindSession(android_id, sessionid, filepath)
        else:
            deletePicture(android_id, sessionid)
    except Exception as e:
        logger.error(f"生成图片: {e}")
    finally:
        session.close()

    return imageurl


@router.post(
    "/{android_id}/picture/push",
    summary="手工推送成功",
    description=f"AIGC 生成图片",
    # tags=["picture"],
)
async def push(android_id: str, url: str = Form()):
    mqtt.publish(f"album/{android_id}/image", url)
    return {"status": True, "msg": f"向终端 {android_id} 推送：{url}"}


@router.put(
    "/{android_id}/picture/retry",
    summary="2D转3D",
    description=f"2D转3D失败重试",
    # tags=["picture"],
)
async def picture_retry(
    android_id: str, sessionid: str = Form(), original: str = Form()
):
    smartsuperv = SmartSuperV()
    data = smartsuperv.uploadFromUrl(android_id, sessionid, original)
    logger.debug(data)
    return data


@router.put(
    "/{android_id}/chatgpt/retry",
    summary="ChatGPT 重试",
    description=f"ChatGPT 丢失重试",
    # tags=["picture"],
)
async def chatgpt_retry(
    android_id: str,
    sessionid: str = Form(None),
    question: str = Form(),
):
    story = chatgpt(android_id, sessionid, question, None)

    # with database.session() as session:
    #     session.query(Picture).filter(Picture.session == sessionid).update(
    #         {Picture.story: story}
    #     )
    #     logger.info(f"Story update Session: {sessionid} Story: {story}")
    return story


@router.post(
    "/{android_id}/chatgpt",
    summary="ChatGPT 查询接口",
    description="GPT-4",
    tags=["ChatGPT"],
)
async def chatgpt(
    android_id: str,
    sessionid: str = Form(None),
    question: str = Form(),
    additional: str = Form(None),
) -> str:
    logger = logging.getLogger("ChatGPT")
    CHATGPT_URL = os.getenv(
        "CHATGPT_URL",
        "http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.com:8080/ask/cache_chatgpt",
    )
    try:
        if baidu.badwords(question):
            return "小朋友对不起，问题太敏感了，我不能帮助你创作这种内容。"
        response = httpx.get(
            CHATGPT_URL,
            params={"question": question, "additional": additional},
            timeout=60,
        )
        if response.status_code == 200:
            res = response.json()
            logger.debug(res)
            answer = res["answer"]
            if sessionid:
                updatePictureStroy(
                    android_id=android_id, sessionid=sessionid, story=answer
                )
            for char in ["\n", "\r"]:
                answer = answer.replace(char, "")

            logger.info(answer)
            return answer
    except Exception as e:
        logger.error(f"ChatGPT: {e}")
    return ""


@router.get(
    "/{android_id}/badwords",
    summary="敏感词测试",
    description=f"检查敏感词是否合规",
    tags=["Test"],
)
async def badwords(question: str):
    status = baidu.badwords(question)
    return DataResponse(status, question, None)


def createPicture(android_id: str, sessionid: str, prompt: str):
    logger = logging.getLogger(sys._getframe().f_code.co_name)
    session = database.session()
    try:
        picture = Picture()
        picture.android_id = android_id
        picture.session = sessionid
        picture.prompt = prompt

        session.add(picture)
        session.commit()
    except Exception as e:
        session.rollback()
    finally:
        session.close()
    logger.info(f"创建会话 设备: {android_id}, 会话ID: {sessionid}, 提示词: {prompt}")


def deletePicture(android_id: str, sessionid: str):
    session = database.session()
    try:
        session.query(Picture).filter(
            Picture.android_id == android_id, Picture.session == sessionid
        ).delete()
        session.commit()
    except Exception as e:
        session.rollback()
        return DataResponse(False, "删除数据", e)
    finally:
        session.close()
    return DataResponse(True, "删除数据", None)


def updatePictureImage(android_id: str, sessionid: str, original: str):
    logger = logging.getLogger(sys._getframe().f_code.co_name)
    session = database.session()
    result = (
        session.query(Picture)
        .filter(Picture.android_id == android_id, Picture.session == sessionid)
        .update({Picture.original: original})
    )
    session.commit()
    session.close()
    logger.info(
        f"Original update Session: {sessionid} Original: {original}, Count: {result}"
    )
    return result


def updatePictureStroy(android_id: str, sessionid: str, story: str):
    logger = logging.getLogger(sys._getframe().f_code.co_name)
    session = database.session()
    result = (
        session.query(Picture)
        .filter(Picture.android_id == android_id, Picture.session == sessionid)
        .update({Picture.story: story})
    )
    session.commit()
    session.close()
    logger.info(f"Story update Session: {sessionid} Story: {story}, Count: {result}")
    return result


def randomImage(prefix: str):
    import os
    from random import choice

    path = "/data/test"
    files = []
    for name in os.listdir(path):
        if os.path.isfile(os.path.join(path, name)):
            files.append(name)
    file = choice(files)
    image = f"{prefix}/{file}"
    # print(file)
    logger.info(f"Random image: {image}")
    return image
