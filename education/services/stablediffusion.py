try:
    import httpx, os, logging, re
    from base64 import b64decode
    from config import IMAGEDIR, IMAGEURL
    from PIL import Image
    from services.baidu import Baidu
except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()


# from uuid import uuid4

# IMAGEDIR = "/tmp"
# IMAGEURL = "https://ss"


class StableDiffusion:
    # url = "http://sd.aigcsst.com:7860/sdapi/v1/txt2img"
    # url = "http://region-8.autodl.pro:39446/sdapi/v1/txt2img"
    url = "https://ai.aigcsst.com/sd/sdapi/v1/txt2img"

    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)
        pass

    def generative(self, prompt: str):
        json = {
            "prompt": prompt,
            "negative_prompt": "",
            "sampler_index": "DPM++ SDE",
            # "seed": 1234,
            "steps": 20,
            "width": 768,
            "height": 1024,
            "cfg_scale": 8,
        }

        # client = httpx.Client(http2=True, verify=False)
        # response = client.post(self.url, json=json, timeout=60)
        response = httpx.post(url=self.url, json=json, timeout=30)
        json = response.json()
        # self.log.info(json)
        self.log.info(f"Prompt: {prompt}")
        return json["images"].pop()

    def save(self, namespace: str, filename: str, images: str):
        # filename = uuid.uuid4() + ".png"
        filepath = f"{IMAGEDIR}/{namespace}/{filename}"
        imageurl = f"{IMAGEURL}/{namespace}/{filename}"
        directory = os.path.dirname(filepath)

        try:
            if not os.path.exists(directory):
                os.makedirs(directory)
                self.log.debug(f"Create directory: {directory}")

            with open(filepath, "wb") as file:
                file.write(b64decode(images))

            img = Image.open(filepath)
            filepath = filepath.replace(".png", ".jpeg")
            quality = 80
            img.save(filepath, format="JPEG", quality=quality)
            self.log.info(
                f"Compress File: {filepath}, Quality: {quality}, Size: {img.size}, Format: {img.format}, Mode: {img.mode}, Version: {Image.__version__}"
            )

            response = {
                "filename": filename,
                "filepath": filepath,
                "imageurl": imageurl,
            }
            self.log.info(f"Picture: {response}")

            return response
        except Exception as e:
            self.log.error(f"{repr(e)}")
            return None

    # def picture(self, android_id: str, session: str, sentence: str):
    #     prompt = re.sub("[\u4e00-\u9fa5]", "", sentence)
    #     images = self.generative(prompt)
    #     # print(images)
    #     file = self.save(f"{android_id}/sd", f"{session}.png", images)
    #     return file

    def picture(self, android_id: str, session: str, sentence: str):
        baidu = Baidu()
        prompt = baidu.translate(sentence)
        images = self.generative(prompt)
        # print(images)
        file = self.save(f"{android_id}/sd", f"{session}.png", images)
        return file


# sd = StableDiffusion()
# sd.picture()
