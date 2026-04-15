import os, time, logging
import pysrt
import httpx
import librosa
from urllib.parse import urlsplit

from moviepy.editor import *
from moviepy.editor import VideoFileClip
from moviepy.editor import CompositeVideoClip
from moviepy.video.fx import fadein, fadeout
from moviepy.editor import TextClip
from moviepy.video.tools.subtitles import SubtitlesClip


logging.basicConfig(
    format="%(levelname)s [%(asctime)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO,
)

workdir = os.path.split(os.path.realpath(__file__))[0]


class Movie:

    font = "苹方-简-细体"

    # fontsize=20
    apiUrl = f"http://localhost:8080"
    # apiUrl = f"https://dev.aigcsst.com"
    # apiUrl = f"https://api.aigcsst.com"

    def __init__(self, api=None) -> None:
        self.font = "雅痞-简-常规体"
        self.jsonData = {}
        self.resources = []
        self.clips = []

        if api:
            self.apiUrl = api

        pass

    def font(self):
        logging.info(TextClip.list("font"))

    def _token(self):
        response = httpx.get(url="".format(id=1), timeout=60)
        json = response.json()
        logging.info(json)

    def create(self, title, backstory, character, storyline, sence):
        # style
        url = f"{self.apiUrl}/picturebook/test/test/create/premium"
        data = {
            "categoryId": 3,
            "title": title,
            "backstory": backstory,
            "character": character,
            "storyline": storyline,
            "sence": sence,
        }
        response = httpx.post(url=url, data=data)
        print(response.text)

    def creation(self, screenplay):
        # logging.info(screenplay)
        url = f"{self.apiUrl}/picturebook/test/test/create/premium"
        try:
            response = httpx.post(url=url, data=screenplay, timeout=60)
            print(response.text)
            json = response.json()
            if json["status"]:
                return json["data"]
        except Exception as e:
            print(f"{e}: {url}")
        return None

    def creation_by_json(self, screenplay):
        # logging.info(screenplay)
        url = f"{self.apiUrl}/picturebook/test/test/create/json"
        try:
            response = httpx.post(url=url, data=screenplay, timeout=60)
            print(response.text)
            json = response.json()
            if json["status"]:
                return json["data"]
        except Exception as e:
            print(f"{e}: {url}")
        return None

    def reading(self, id):
        url = f"{self.apiUrl}/picturebook/test/test/open/{id}"
        logging.info(url)
        response = httpx.get(url=url, timeout=60)
        json = response.json()
        if json["status"]:
            self.jsonData = json["data"]
            logging.info(self.jsonData["title"])

    def get(self, session):
        url = f"{self.apiUrl}/picturebook/test/test/session"
        logging.info(url)
        params = {"session": session}
        response = httpx.get(url=url, params=params, timeout=60)
        json = response.json()
        if json["status"]:
            self.jsonData = json["data"]
            logging.info(self.jsonData["title"])
            return True
        return False

    def open(self, id):
        # self.apiUrl = "http://localhost:8080"
        url = f"{self.apiUrl}/picture/test/test/movie/{id}"
        logging.info(url)
        response = httpx.get(url=url, timeout=60)
        json = response.json()
        if json["status"]:
            self.jsonData = json["data"]
            # logging.info(self.jsonData)
            logging.info(self.jsonData["title"])

    def get_filename_from_url(self, url=None):
        if url is None:
            return None
        urlpath = urlsplit(url).path
        return os.path.basename(urlpath)

    def download(self, tmpdir="/tmp/movie"):
        self.workdir = tmpdir + "/" + self.jsonData["title"]
        if not os.path.exists(self.workdir):
            os.makedirs(self.workdir)
        files = []
        if "cover" in self.jsonData:
            files.append(self.jsonData["cover"])
            files.append(self.jsonData["audio"])
        else:
            self.jsonData["cover"] = self.jsonData["story"][0]["image"]
        for story in self.jsonData["story"]:
            files.append(story["image"])
            files.append(story["audio"])
            self.resources.append(
                {
                    "subtitle": story["title"],
                    "image": self.workdir
                    + "/"
                    + self.get_filename_from_url(story["image"]),
                    "audio": self.workdir
                    + "/"
                    + self.get_filename_from_url(story["audio"]),
                }
            )

        for url in files:
            resourceFile = self.workdir + "/" + self.get_filename_from_url(url)
            if not os.path.exists(resourceFile):
                response = httpx.get(url=url, timeout=60)
                with open(resourceFile, mode="wb") as file:
                    file.write(response.content)
            if url == self.jsonData["audio"]:
                self.jsonData["audio"] = resourceFile

    def addAudio(self):
        # audioClips = []
        # for resource in resources:
        #     audio = resource['audio']
        #     audioFileClip = AudioFileClip(audio)
        #     audioClips.append(audioFileClip)

        # concat = concatenate_audioclips(audioClips)
        # concat.write_audiofile("final.mp3")
        pass

    def editing(self):
        # for item in range(1,6):
        #     resources.append({"image":f"{item}.png","audio":f"{item}.mp3"})
        timeline = 1

        if "cover" in self.jsonData:
            cover = self.jsonData["cover"]
            audio = self.jsonData["audio"]
            duration = librosa.get_duration(path=audio) + 0.5
            audioFileClip = AudioFileClip(audio).set_start(timeline)
            coverImageClip = (
                ImageClip(cover, duration=duration)
                .set_start(1)
                .set_audio(audioFileClip)
            )
            self.clips.append(coverImageClip)
            timeline += duration
            logging.info(f"cover={cover} duration={duration} timeline={timeline}")

        logging.debug(self.resources)

        subs = pysrt.SubRipFile(0)
        countClip = 1

        for resource in self.resources:

            subtitle = resource["subtitle"]
            image = resource["image"]
            audio = resource["audio"]

            duration = librosa.get_duration(path=audio) + 0.5

            audioFileClip = AudioFileClip(audio).set_start(timeline)
            imageClip = (
                ImageClip(image)
                .set_start(timeline)
                .set_duration(duration)
                .set_audio(audioFileClip)
            )

            # 添加淡入和淡出效果
            imageClip = fadein.fadein(imageClip, 1)  # 从开始处淡入2秒
            imageClip = fadeout.fadeout(imageClip, 1)  # 从结束处淡出2秒

            # image = image.set_position(('center', 'top'))
            # # image = image.resize(height=200)
            # # image.write_videofile("movie.mp4",fps=30)
            self.clips.append(imageClip)

            # # 添加文字解释
            # textClip = TextClip(subtitle, fontsize=50, color="white",font=self.font,stroke_color='grey', stroke_width=0)
            # textClip = textClip.set_start(self.timeline).set_position(("center", "bottom")).set_duration(3)  # 在底部显示5秒
            # self.subtitles.append(textClip)
            if subtitle:
                subs.append(
                    pysrt.SubRipItem(
                        countClip,
                        pysrt.SubRipTime(seconds=timeline),
                        pysrt.SubRipTime(seconds=timeline + 5),
                        subtitle,
                    )
                )
            timeline += duration
            countClip += 1
            logging.info(f"subtitle={subtitle} duration={duration} timeline={timeline}")

        copyrightImageClip = ImageClip(
            workdir + "/icon_960_640.png", duration=3
        ).set_start(timeline)
        self.clips.append(copyrightImageClip)

        subs.save(self.workdir + "/" + "subtitles.srt", encoding="utf-8")

    def export(self, output=None):
        if output is None:
            output = "/Users/neo/Movies/storytelling/" + self.jsonData["title"] + ".mp4"

        finalclip = concatenate_videoclips(self.clips)
        finalclip.write_videofile(output, fps=5, audio_codec="aac")

    def composite(self, output=None):
        if output is None:
            output = "/Users/neo/Movies/storytelling/" + self.jsonData["title"] + ".mp4"

        finalclip = concatenate_videoclips(self.clips)
        # self.subtitles.insert(0,finalclip)
        # for textClip in self.subtitles:
        #     self.clips.append(textClip)

        title = self.jsonData["title"]
        titleTextClip = (
            TextClip(title, fontsize=70, color="white", font=self.font)
            .set_position(("center", "center"))
            .set_duration(2)
        )
        # set_pos((50, 50)).
        # titleTextClip = TextClip(f"《{title}》", fontsize=70, color="white",font=self.font,size=coverImageClip.size,stroke_color='grey', stroke_width=0).set_start(0).set_position(("center", "bottom")).set_duration(2)
        # self.subtitles.insert(0,titleTextClip)
        generator = lambda txt: TextClip(
            txt, font=self.font, fontsize=20, color="yellow"
        )
        # ,stroke_color='white', stroke_width=0.5
        subtitles = SubtitlesClip(self.workdir + "/subtitles.srt", generator)
        subtitles = subtitles.set_position(("center", "bottom"))

        movie = CompositeVideoClip([finalclip, titleTextClip, subtitles])
        movie.write_videofile(output, fps=5, audio_codec="aac")

    def subtitles(self, output="movie.mp4"):
        output = "/Users/neo/Movies/storytelling/" + self.jsonData["title"] + ".mp4"
        generator = lambda txt: TextClip(
            txt, font=self.font, fontsize=20, color="yellow"
        )
        subtitles = SubtitlesClip(self.workdir + "/subtitles.srt", generator)
        subtitles = subtitles.set_position(("center", "bottom"))
        self.clips.append(subtitles)
        movie = CompositeVideoClip(self.clips)
        movie.write_videofile(
            output, fps=5, codec="libx264", audio_codec="aac", threads=4
        )


try:

    # ids = [11, 27, 30, 32, 33, 34, 35, 39, 40, 43, 45, 48, 50, 75, 65, 81, 82, 83, 84]
    # ids =[81,82,83,84]
    ids = [100]

    # ids = [10, 40, 42, 45]

    # movie = Movie()
    # session = movie.creation(screenplay)
    # # session = "795cf208-0d0d-4f01-8358-65579ebab883"
    # if session:
    #     while True:
    #         time.sleep(10)
    #         if movie.get(session):
    #             movie.download()
    #             movie.editing()
    #             movie.export()
    #             break

    # for id in ids:
    # movie = Movie()
    # match.token()
    # movie.reading(122)
    # movie.open(id)
    # movie.download()
    # movie.editing()
    # movie.export()

    # movie.composite()
    # movie.export("output.mp4")
    # movie.subtitles()

except KeyboardInterrupt as e:
    logging.error(e)
