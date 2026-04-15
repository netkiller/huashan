#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-08-11
##############################################
# pip install pypinyin cn2an
# from pypinyin import lazy_pinyin, load_phrases_dict, load_single_dict
from module.pinyin import Pinyin
from cn2an import cn2an
import requests
from uuid import uuid4
import re, sys
import logging


# logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="[%(asctime)s] %(levelname)-5s [%(module)s.%(name)s.%(funcName)s: %(lineno)d] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")


class Skill:
    skills = {}

    def __init__(self, question: str = None) -> None:
        if question:
            self.question = question
        self.log = logging.getLogger(__class__.__name__)
        self.pinyin = Pinyin()

    def add(self, skill):
        self.skills[skill.entrypoint] = skill

    def matching(self):
        question = self.pinyin.pinyin(self.question)
        purpose = {}
        for entrypoint, skill in self.skills.items():
            self.log.debug(f"Entrypoint {entrypoint}")
            if entrypoint == "**LASTLY**":
                continue
            pinyin = self.pinyin.pinyin(entrypoint)
            # self.log.debug(f"Entrypoint {entrypoint}: {pinyin}, Question {self.question}: {question}")
            pattern = re.compile(pinyin)
            result = pattern.findall(question)
            if result:
                purpose = skill.semantic(self.question)
                self.log.debug(f"Skill: {skill.name}, Entrypoint: {entrypoint}, Question: {self.question} - {question}, Pattern: {result}, Result: {purpose}")
                if not purpose:
                    continue
                return purpose
        self.log.debug("-" * 50)
        if "**LASTLY**" in self.skills.keys():
            skill = self.skills["**LASTLY**"]
            purpose = skill.semantic(self.question)
            return purpose

        return SkillComponent().response()

    def run(self):
        self.matching()
        print(self.purpose)
        pass

    def debug(self):
        for name, skill in self.skills.items():
            self.log.debug(f"{name}, {skill.name}")

    def test(self, question: str = None):
        if question:
            self.question = question

        print(self.matching())


class SkillComponent:
    AUDIO = "audio"
    BOOK = "book"
    CONTROLLER = "controller"

    status = False
    name = ""
    skill = ""
    vendor = "netkiller"
    category = ""
    question = ""
    entrypoint = ""
    purpose = ""
    slots = []
    corpus = {}
    answer = ""

    pattern = {AUDIO: r"(打开|播放){skill}第(?P<volume>.+)(部|辑|集|册|卷|篇|章|节|段)", BOOK: r".*(读|阅读|诵读|朗读){skill}第(?P<volume>.+)(部|辑|集|册|卷|篇|章|节|段)"}

    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)
        self.skill = __class__.__name__
        # self.session = uuid.uuid5(uuid.NAMESPACE_DNS, "netkiller.cn").hex
        self.session = uuid4().hex

        # load_single_dict({ord("零"): "零", ord("一"): "一", ord("二"): "二", ord("三"): "三", ord("四"): "四", ord("五"): "五", ord("六"): "六", ord("七"): "七", ord("八"): "八", ord("九"): "九", ord("十"): "十", ord("百"): "百", ord("千"): "千", ord("万"): "万", ord("亿"): "亿"})

        # load_phrases_dict(
        #     {
        #         "一卷": [["一"], ["juan"]],
        #         "一百": [["一"], ["百"]],
        #     }
        # )

        self.pinyin = Pinyin()
        self.exclude = ["零", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "百", "千", "万", "亿"]

    def __str__(self) -> str:
        return self.name

    def corpus(self):
        pass

    def semantic(self, question):
        return self.response()

    def response(self, data=None):
        data = {"status": self.status, "skill": self.skill, "uuid": self.session, "name": self.name, "category": self.category, "question": self.question, "entrypoint": self.entrypoint, "purpose": self.purpose, "answer": self.answer, "data": data}
        # self.log.debug(data)
        return data


class ControllerSkillComponent(SkillComponent):
    def __init__(self, question: str = None) -> None:
        if question:
            self.question = question

        self.name = "控制"
        self.skill = __class__.__name__
        self.category = "控制"
        self.entrypoint = "音乐|视频"
        self.corpus = {r"打开|关闭|结束|开启|停止|暂停|继续": SkillComponent.CONTROLLER}

    def semantic(self, question):
        pass


class Religion(SkillComponent):
    category = "宗教"

    def __init__(self) -> None:
        super().__init__()

    def semantic(self, question):
        self.question = question
        data = {}
        for pattern, func in self.corpus.items():
            purpose = self.pinyin.pinyin(pattern)
            question = self.pinyin.pinyin(question)
            # pattern = re.compile(regular)
            match = re.search(purpose, question)
            self.log.debug(f"Pattern: [{pattern}] - [{purpose}], Question: {question}, Match: {match}")
            if match:
                self.purpose = pattern
                volume = match.groupdict().get("volume")
                self.log.debug(f"{func}: {match.groups()}, Volume: {volume}")

                if func == SkillComponent.AUDIO:
                    data = self.__play(volume)
                    # data = eval("self." + func + "")
                    break
                elif func == SkillComponent.BOOK:
                    data = self.__read(volume)
                    break

        self.log.debug(f"{func}: {data}")
        if data:
            self.status = True
            self.answer = f"为您{self.question}"
            return self.response(data)
        else:
            return None

    def __play(self, track=None):
        try:
            if track:
                number = int(cn2an(track, "smart"))
                self.log.info(f"{track}, {number}")
                return {"cover": self.datas["audio"]["cover"], "track": {number: self.datas["audio"]["track"][number]}}
            else:
                return self.datas["audio"]
        except Exception as err:
            self.log.error(err)
            return None

    def __read(self, chapter=None):
        try:
            if chapter:
                number = int(cn2an(chapter, "smart"))
                self.log.info(f"{chapter}, {number}")
                return {"cover": self.datas["audio"]["cover"], "chapter": {number: self.datas["audio"]["track"][number]}}
            else:
                return self.datas["audio"]
        except KeyError as err:
            return None


class BibleSkillComponent(Religion):
    entrypoint = "圣经|书圣|上帝|天主|神父|牧师|耶稣|约翰|基督"
    datas = {
        "audio": {
            "cover": "https://www.netkiller.cn/bible/audio/cover.png",
            "track": {
                1: {"url": "https://www.netkiller.cn/bible/audio/1.mp3"},
                2: {"url": "https://www.netkiller.cn/bible/audio/2.mp3"},
                3: {"url": "https://www.netkiller.cn/bible/audio/3.mp3"},
            },
        },
        "book": {"cover": "https://www.netkiller.cn/bible/audio/cover.png", "chapter": {1: {"url": "https://www.netkiller.cn/bible/book/1.txt"}, 108: {"url": "https://www.netkiller.cn/bible/audio/108.mp3"}}},
    }

    def __init__(self, question: str = None) -> None:
        super().__init__()

        self.name = "圣经"
        self.skill = __class__.__name__
        self.corpus = {
            r"(打开|播放)圣经$": SkillComponent.AUDIO,
            self.pattern[SkillComponent.AUDIO].format(skill=self.name): SkillComponent.AUDIO,
            self.pattern[SkillComponent.BOOK].format(skill=self.name): SkillComponent.BOOK,
        }
        self.pinyin.setExclude(self.exclude)

    def __str__(self) -> str:
        return self.name
        pass


class ChatGPTSkillComponent(SkillComponent):
    def __init__(self, question: str = None) -> None:
        super().__init__()

        self.skill = __class__.__name__
        self.category = "人工智能"
        self.entrypoint = "**LASTLY**"

    def semantic(self, question=None) -> dict:
        self.question = question
        try:
            data = self.__chatgpt(question)
            # self.log.debug(f"Semantic: {data}")
            if data:
                self.status = True
                self.name = data["model"]
                self.answer = data["answer"]
                return self.response(data)
        except Exception as e:
            self.log.error(str(e))
        return None

    def __chatgpt(self, question: str) -> dict:
        try:
            chatgpt = self.callback(question)
            self.log.debug(f"ChatGPT: {chatgpt}, type: {type(chatgpt)}")
            return chatgpt
        except Exception as e:
            self.log.error(str(e))
        return ""

    def setCallback(self, callback) -> dict:
        self.callback = callback


# from skill import *

# skill = Skill()
# # skill.add(ControllerSkillComponent())
# skill.add(BibleSkillComponent())
# gpt = ChatGPTSkillComponent()


# def callback(question: str):
#     return "hello:" + question


# gpt.setCallback(callback)

# skill.add(gpt)
# skill.debug()
# # skill.session()
# # skill.test("打开音乐播放器")
# # skill.test("播放圣经")
# # skill.test("打开圣经")
# skill.test("播放圣经第二卷")
# # skill.test("打开圣经第一卷")
# # skill.test("阅读圣经第一卷")
# # skill.test("阅读圣经第一百零八卷")
# skill.test("介绍一下深圳")
