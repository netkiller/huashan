try:
    from sqlalchemy import and_
    from models import session, database
    from routers import DataResponse
    from models.model import Member, Picture
    from services import Common
    from services.baidu import Baidu
    from services.smartsuperv import SmartSuperV
    from services.mqtt import Mqtt
    from uuid import uuid4
    import requests, os
except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()


class PictureService(Common):
    def __init__(self) -> None:
        super().__init__()
        self.smartsuperv = SmartSuperV()
        self.baidu = Baidu()

    def create(self, android_id: str, sessionid: str, sentence: str):
        # sessionid = uuid4()


    def updateStroy(self, android_id: str, sessionid: str, story: str):
        session = database.session()
        result = session.query(Picture).filter(Picture.android_id == android_id, Picture.session == sessionid).update({Picture.story: story})
        session.commit()
        session.close()
        return result

    def update3DPicture(self, sessionid: str, thumbnail: str, image: str):
        session = database.session()
        result = session.query(Picture).filter(Picture.session == sessionid).update({Picture.thumbnail: thumbnail, Picture.image: image})
        session.commit()
        session.close()
        return result

    def chatgpt(self, android_id: str, sessionid: str, question: str, additional: str = None):
        # self.updateStroy(android_id=android_id, sessionid=sessionid, story="answer")
        CHATGPT_URL = os.getenv("CHATGPT_URL", "http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.com:8080/ask/cache_chatgpt")
        try:
            response = requests.get(CHATGPT_URL, params={"question": question, "additional": additional})
            res = response.json()
            if response.status_code == 200:
                answer = res["answer"]
                for char in ["\n", "\r"]:
                    answer = answer.replace(char, "")
                self.updateStroy(android_id=android_id, sessionid=sessionid, story=answer)
                return answer
            else:
                return ""
        except Exception as e:
            return ""
