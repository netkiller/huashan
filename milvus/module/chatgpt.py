import openai, requests, logging
from config import OPENAI_API_KEY, CHATGPT_URL


class ChatGPT:
    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)
        openai.api_key = OPENAI_API_KEY
        self.log.info(f"OPENAI_API_KEY={OPENAI_API_KEY}")

    def chatgpt35(self, question, additional=""):
        answer = ""
        try:
            completion = openai.ChatCompletion.create(model="gpt-3.5-turbo", messages=[{"role": "user", "content": question + additional}])
            self.log.debug(f"Chatgpt: {completion}")
            answer = completion.choices[0].message.content

        except Exception as e:
            self.log.error(e)

        return answer

    def chatgpt(self, question: str, additional: str = ""):
        try:
            answer = self.chatgpt35(question, additional)
            return {"status": True, "msg": "查询成功", "data": {"question": question, "answer": answer}}
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def chatgpt_url(self, question: str, additional=None) -> str:
        try:
            response = requests.get(CHATGPT_URL, params={"question": question, "additional": additional})
            res = response.json()
            self.log.info(res)
            if response.status_code == 200:
                return res["answer"]
            else:
                return ""
        except Exception as e:
            self.log.error(e)
            return ""
