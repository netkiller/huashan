try:
    import httpx, uuid, logging, os
    from config import IMAGEDIR, IMAGEURL
    from PIL import Image
except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()


class Common:
    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)
        pass

    def response(self, status: bool = False, msg: str = None, data: any = None) -> dict:
        return {"status": status, "msg": msg, "data": data}

    def save(self, url: str, namespace: str, filename: str = None):
        if not filename:
            filename = uuid.uuid1() + ".png"
        filepath = f"{IMAGEDIR}/{namespace}/{filename}"
        imageurl = f"{IMAGEURL}/{namespace}/{filename}"
        directory = os.path.dirname(filepath)
        try:
            if not os.path.exists(directory):
                os.makedirs(directory)
                self.log.debug(f"Create directory: {directory}")

            response = httpx.get(url=url, timeout=60)

            with open(filepath, "wb") as file:
                file.write(response.content)

            response = {
                "filename": filename,
                "filepath": filepath,
                "imageurl": imageurl,
            }
            self.log.debug(f"Picture save: {response}")
            return response
        except Exception as e:
            self.log.error(f"{repr(e)}")
            return None

    def compress(self, namespace: str, filepath, quality: int = 80):
        try:
            img = Image.open(filepath)
            filepath = filepath.replace(".png", ".jpeg")
            img.save(filepath, format="JPEG", quality=quality)
            self.log.debug(
                f"File: {filepath}, Quality: {quality}, Size: {img.size}, Format: {img.format}, Mode: {img.mode}, Version: {Image.__version__}"
            )
            filename = os.path.basename(filepath)
            imageurl = f"{IMAGEURL}/{namespace}/{filename}"
            return {"filename": filename, "filepath": filepath, "imageurl": imageurl}
        except IOError as e:
            self.log.error(e)
            return None


# class Service(Common):
#     def __init__(self) -> None:
#         pass
