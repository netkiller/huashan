try:
    import httpx
    import json
    import logging
    from services import Common
    import time
    from hashlib import md5
    from urllib.parse import urlencode
    from random import randint

except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

# API_KEY = "Ywmfkxkc4ltXzNzjQL5Ppf5O"
# SECRET_KEY = "31XMAv6Kv5NyvGomsFsWeE5XB4GDLVds"

API_KEY = "xVOHG2pTSSDv0b2z1i7WIU2V"
SECRET_KEY = "n0yQekcxNFrUakic15ak0EkKzBvHDglo"


class Baidu(Common):
    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)

    def get_access_token(self):
        # url = "https://aip.baidubce.com/oauth/2.0/token?client_id=Ywmfkxkc4ltXzNzjQL5Ppf5O&client_secret=31XMAv6Kv5NyvGomsFsWeE5XB4GDLVds&grant_type=client_credentials"

        # payload = json.dumps("")
        # headers = {"Content-Type": "application/json", "Accept": "application/json"}

        # response = httpx.request("POST", url, headers=headers, data=payload)

        # print(response.text)

        """
        使用 AK，SK 生成鉴权签名（Access Token）
        :return: access_token，或是None(如果错误)
        """
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": API_KEY,
            "client_secret": SECRET_KEY,
        }
        return str(
            httpx.post(url, params=params, timeout=30).json().get("access_token")
        )

    def generative(self, prompt):
        url = (
            "https://aip.baidubce.com/rpc/2.0/ernievilg/v1/txt2imgv2?access_token="
            + self.token
        )

        payload = json.dumps(
            {
                "prompt": prompt,
                "version": "v2",
                "width": 720,
                "height": 1280,
                "image_num": 1,
            }
        )
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        data = []
        response = httpx.post(url, headers=headers, data=payload, timeout=30)

        if response.status_code == 200:
            self.log.info(response.json())
            jsonObject = response.json()
            data = jsonObject.get("data")
        else:
            self.log.error(data)

        return data

    def task(self, task_id):
        url = (
            "https://aip.baidubce.com/rpc/2.0/ernievilg/v1/getImgv2?access_token="
            + self.token
        )

        payload = json.dumps({"task_id": task_id})
        headers = {"Content-Type": "application/json", "Accept": "application/json"}

        response = httpx.post(url, headers=headers, data=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            self.log.info(data)
            status = data["data"]["task_status"]

            images = []
            if status == "FAILED":
                return []
            elif status == "SUCCESS":
                sub_task_result_list = data["data"]["sub_task_result_list"]
                for final_image_list in sub_task_result_list:
                    self.log.debug(final_image_list)
                    for img in final_image_list["final_image_list"]:
                        if "img_url" in img:
                            images.append(img["img_url"])

            else:
                time.sleep(2)
                return self.task(task_id)

            return images

    def translate(self, english: str):
        # 文档地址：https://api.fanyi.baidu.com/product/113
        appId = "20231116001882355"
        appSecret = "tGEi3gjc0wc5p1tRe1Hm"
        chinese = None
        try:
            salt = randint(0, 99999999)
            sign = md5(
                f"{appId}{english}{salt}{appSecret}".encode(encoding="UTF-8")
            ).hexdigest()
            params = {
                "q": english,
                # "from": "en",
                # "to": "zh",
                "from": "zh",
                "to": "en",
                "appid": appId,
                "salt": salt,
                "sign": sign,
            }
            response = httpx.get(
                url="http://api.fanyi.baidu.com/api/trans/vip/translate", params=params
            )

            if response.status_code == 200:
                data = response.json()
                self.log.info(data)
                chinese = data["trans_result"].pop()["dst"]
            else:
                self.log.warn(f"Code: {response.status_code}, {response.reason_phrase}")

        except Exception as e:
            self.log.error(f"translate: {repr(e)}")

        return chinese

    # def picture(self, sentence):
    #     try:
    #         data = self.generative(sentence)
    #         taskId = data["task_id"]
    #         images = self.task(taskId)
    #         data = []
    #         for image in images:
    #             img = self.save(image, f"2d/{uuid.uuid1()}.png")
    #             data.append(img["imageurl"])
    #         response = self.response(True, "百度", data)
    #         self.log.info(response)
    #         return response
    #     except Exception as e:
    #         self.log.error(f"Picture: {repr(e)}")
    #         return self.response(False, e)

    # def picture(self, sentence: str):
    #     try:
    #         data = self.generative(sentence)
    #         taskId = data["task_id"]
    #         image = self.task(taskId).pop()
    #         self.log.info(image)
    #         return image
    #     except Exception as e:
    #         self.log.error(f"Picture: {repr(e)}")
    #         return self.response(False, e)

    def picture(self, android_id: str, session: str, sentence: str):
        try:
            self.token = self.get_access_token()
            data = self.generative(sentence)
            taskId = data["task_id"]
            image = self.task(taskId).pop()
            file = self.save(image, f"{android_id}/baidu", f"{session}.png")
            self.log.info(file)
            return file
        except Exception as e:
            self.log.error(f"Picture: {repr(e)}")
            return self.response(False, e)

    def badwords(self, question: str):
        try:
            from config import API_KEY, SECRET_KEY

            # self.cache.select(0)
            # digest = md5(f"{question}".encode(encoding="UTF-8")).hexdigest()
            # key = f"badwords:{digest}"
            # if self.cache.exists(key) == 1:
            #     status = json.loads(self.cache.get(key))
            #     self.log.info(
            #         f"Badwords Cache hit: {question}, key: {key}, value {status}"
            #     )
            #     return status
            # else:
            params = {
                "grant_type": "client_credentials",
                "client_id": API_KEY,
                "client_secret": SECRET_KEY,
            }
            token = str(
                httpx.post(
                    url="https://aip.baidubce.com/oauth/2.0/token", params=params
                )
                .json()
                .get("access_token")
            )
            payload = urlencode({"text": question})
            headers = {
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            }
            response = httpx.post(
                url="https://aip.baidubce.com/rest/2.0/solution/v1/text_censor/v2/user_defined?access_token="
                + token,
                headers=headers,
                data=payload,
            )
            result = response.json()
            self.log.info(
                f"Badwords: ({response.status_code}, {response.reason_phrase}): {result}"
            )

            if "conclusion" in result and result["conclusion"] == "不合规":
                return True
            else:
                return False

            # self.cache.set(key, json.dumps(status))
            # self.cache.expire(key, REDIS_EXPIRE)

            # return status
        except Exception as e:
            self.log.error(f"Badwords exception: {e}")
            return False

    def main(self) -> int:
        data = self.generative("画一张老鼠")
        print(f"TT: {data}")
        taskId = data["task_id"]
        print(f"taskId: {taskId}")
        images = self.task(taskId)
        print(images)
        return 0


# if __name__ == "__main__":
#     baidu = Baidu()
#     chinese = baidu.translate("一只快乐的小鹿在森林里玩耍")
#     print(chinese)
#     baidu.main()
