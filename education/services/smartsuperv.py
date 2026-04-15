try:
    import httpx
    import logging
    import uuid
    from .mqtt import Mqtt
    from services import Common
    from config import (
        REDIS_HOST,
        REDIS_PORT,
        REDIS_DB,
        REDIS_PASSWORD,
        REDIS_EXPIRE,
        TMPDIR,
    )
    from redis import Redis

    from models import database
    from models.model import Picture

except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()


class SmartSuperV(Common):
    apiKey = "SSV-SVPLAYER-KEY:C833DFF4B38FC8D2"
    apiSecret = "SSV-SVPLAYER-SECRET:JQLP29HUBASRQGHGRJGD4X0XRRWRWRXW9VLYUWD5Q57U35MPKZYUPUKRBE65KWCB"

    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)
        self.mqtt = Mqtt()
        self.cache = Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            db=REDIS_DB,
            password=REDIS_PASSWORD,
            decode_responses=True,
        )
        self.prefix = "picture:3d:"
        self.expire = 600

    def updateApi(self):
        # headers = {"Content-Type": "application/json", "Accept": "application/json"}
        url = "https://2to3gateway.smartsuperv.com/api/publicApi/getGlassesFree3DConvertApi"
        data = {
            "apiKey": self.apiKey,
            "apiSecret": self.apiSecret,
            "convertFormat": "49View",
            "exportFormat": "1",
            "zeroPlaneParam": 0.5,
            "strength3DParam": 10,
            "fileType": 1,
        }
        response = httpx.post(url=url, json=data, timeout=30)
        self.log.info(f"{response.status_code} : {response.json()}")
        if response.status_code == 200:
            jsonData = response.json()
            if jsonData["msg"] == "success!":
                return jsonData["data"]
        return None

    def upload(self, filepath):
        api = self.updateApi()
        if api:
            convertId = api["convertId"]
            updateApi = api["updateApi"]
            data = {"convertId": convertId}
            files = {"file": open(filepath, "rb")}
            response = httpx.post(url=updateApi, data=data, files=files, timeout=60)
            self.log.info(response.json())
            return response.json()
        return {}

    def notification(self, data: dict) -> dict:
        sessionKey = self.prefix + data["convertId"]
        sessionid = self.cache.get(sessionKey)

        androidKey = self.prefix + data["convertId"] + ":android"
        android_id = self.cache.get(androidKey)

        self.log.info(data)
        coverUrl = data["coverUrl"]
        thumbnailFile = self.save(
            coverUrl, f"{android_id}/thumbnail", f"{sessionid}.png"
        )
        thumbnail = thumbnailFile["filename"]

        downloadUrl = data["downloadUrl"]
        imageFile = self.save(downloadUrl, f"{android_id}/3d", f"{sessionid}.png")
        if imageFile:
            imageCompress = self.compress(f"{android_id}/3d", imageFile["filepath"])
            image = imageCompress["imageurl"]

            self.mqtt.publish(f"album/{android_id}/image", image)
            update = self.update3DPicture(sessionid, thumbnail, image)

            self.log.info(
                f"Notification thumbnail: {thumbnailFile}, image: {imageFile}, compress: {imageCompress}"
            )
            return {"code": update, "data": data, "msg": "下载成功"}
        else:
            return {"code": 0, "data": data, "msg": "下载失败"}

    def progress(self, data: dict) -> dict:
        androidKey = self.prefix + data["convertId"] + ":android"
        android_id = self.cache.get(androidKey)

        progressbar = data["progress"]
        self.log.info(data)
        self.mqtt.publish(f"album/{android_id}/progress", f"{progressbar}")
        return {"code": 1, "data": data, "msg": "成功"}

    def status(self, data: dict) -> dict:
        code = {
            0: "等待文件上传",
            1: "等待转制",
            2: "开始转制",
            3: "转制成功",
            4: "转制失败",
            5: "文件被下载",
            6: "文件已经删除",
            7: "未知错误",
            8: "API失效",
            9: "convertId参数异常",
            10: "转制格式不支持",
            11: "49view格式,宽高比必须3:4",
            12: "文件类型跟申请不匹配",
            13: "上传文件缺失或者格式错误",
            14: "非法内容,内容不健康",
        }
        message = code[data["status"]]
        response = {"code": 1, "data": data, "msg": message}
        self.log.info(response)
        return response

    def uploadFromUrl(self, android_id: str, sessionid: str, url: str):
        response = httpx.get(url=url)
        filepath = f"{TMPDIR}/{uuid.uuid1()}.png"
        with open(filepath, "wb") as file:
            file.write(response.content)
        # self.log.debug(filepath)

        return self.uploadBindSession(android_id, sessionid, filepath)

    def uploadBindSession(self, android_id: str, sessionid: str, filepath: str):
        data = self.upload(filepath)
        if data:
            sessionKey = self.prefix + data["data"]["convertId"]
            self.cache.set(sessionKey, sessionid)
            self.cache.expire(sessionKey, self.expire)

            androidKey = self.prefix + data["data"]["convertId"] + ":android"
            self.cache.set(androidKey, android_id)
            self.cache.expire(androidKey, self.expire)

            self.log.info(
                f"uploadBindSession: {data}, Session Key: {sessionKey}, Android Key: {androidKey}"
            )
        else:
            self.log.error(f"SmartSuperV 接口异常: {data}")
        return data

    def update3DPicture(self, sessionid: str, thumbnail: str, image: str):
        session = database.session()
        result = (
            session.query(Picture)
            .filter(Picture.session == sessionid)
            .update({Picture.thumbnail: thumbnail, Picture.image: image})
        )
        session.commit()
        session.close()
        return result


# v = SmartSuperV()
# v.upload("/Users/neo/Downloads/cat.png")

# v.uploadFromUrl("http://aigc-t2p.bj.bcebos.com/artist-long/115725337_0_final.png?authorization=bce-auth-v1%2F174bf5e9a7a84f55a8e85b1cc5d62b1d%2F2023-10-27T09%3A56%3A39Z%2F3600%2Fhost%2F7a5a12c1d2cd94faba85fdf9a7c349f0a341e9d9b39af8b01a38426ed3c07afa")
# v.uploadFromUrl("https://img.aigcsst.com/2d/09c53eae-7863-11ee-8344-0242ac12000c.png")
