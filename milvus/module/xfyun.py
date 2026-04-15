# coding:utf-8
import urllib.request
import json
import hashlib
import random
import string
import datetime
from datetime import datetime, timezone, timedelta
from urllib.parse import urlencode
import hmac
import base64
from hashlib import sha1, md5


class TextModeration(object):
    def __init__(self, appId, apiKey, apiSecret):
        self.post_text_url = "https://audit.iflyaisol.com/audit/v2/syncText"
        self.post_blacklist = "https://audit.iflyaisol.com/audit_res/v1/wordLib/createBlack"
        self.addWordurl = "https://audit.iflyaisol.com/audit_res/v1/wordLib/addWord"
        self.selectLibDetailurl = "https://audit.iflyaisol.com/audit_res/v1/wordLib/info"
        self.deletKeyWordurl = "https://audit.iflyaisol.com/audit_res/v1/wordLib/delWord"
        self.selectLiburl = "https://audit.iflyaisol.com/audit_res/v1/wordLib/list"
        self.deletLiburl = "https://audit.iflyaisol.com/audit_res/v1/wordLib/delete"
        self.post_whitelist = "https://audit.iflyaisol.com/audit_res/v1/wordLib/createWhite"

        self.app_id = appId
        self.api_key = apiKey
        self.api_secret = apiSecret

    # 1、鉴权参数
    def sign_param(self):
        # 1、获取utc时间
        tz = timezone(timedelta())
        fmt = "%Y-%m-%dT%H:%M:%S%z"
        zoned_time = datetime.today().astimezone(tz)
        zoned_time = str(zoned_time.strftime(fmt))
        # 2、url参数
        data_dict = {"appId": self.app_id, "accessKeyId": self.api_key, "accessKeySecret": self.api_secret, "utc": zoned_time, "uuid": "".join(random.sample(string.ascii_letters + string.digits, 32))}  # 随机生成
        # 参数字典倒排序为列表
        params_list = sorted(data_dict.items(), key=lambda e: e[0], reverse=False)
        # 还原字典
        params_str_dict = dict(params_list)
        # 然后urlencode
        params_str_urlencode = urlencode(params_str_dict)
        # print("params_url:",params_str_urlencode)
        return params_str_dict, params_str_urlencode

    # 2、鉴权获取
    def get_sign(self, secret):
        # 1、生成baseString
        params_str_dict, params_str_urlencode = self.sign_param()
        baseString = hmac.new(secret.encode("utf-8"), params_str_urlencode.encode("utf-8"), digestmod=hashlib.sha1).digest()
        # 2、得到signature
        signature = base64.b64encode(baseString).decode(encoding="utf-8")
        # 3、url参数加上signature
        params_str_dict["signature"] = signature
        # print("params_str_dict:", params_str_dict)
        # 4、：换=，去”“
        params_str = str(params_str_dict).replace(":", "=").replace(" ", "").replace("'", "")
        return params_str, params_str_dict

    # 3、获得请求结果
    def get_resp(self, request_url, bussiness_param_json):
        # 0、获取鉴权参数字典、鉴权参数url
        param_str, params_str_dict = self.get_sign(self.api_secret)
        param_str_url = urlencode(params_str_dict)
        # 1、拼接url
        url = request_url + "?" + param_str_url
        print("\n最终请求地址：", url)
        # 2、发送请求
        headers = {"Content-Type": "application/json;charset=UTF-8"}
        req = urllib.request.Request(url, bussiness_param_json, headers)
        urlResp = urllib.request.urlopen(req)
        resp = urlResp.read().decode("utf-8")
        return resp

    # 4、文本审核
    def text_moderate(self, text):
        # 文本审核业务参数
        text = text.replace(" ", "")
        print("上传文本：", text)
        moderate_param = {"content": text, "is_match_all": 1}
        moderate_json = bytes(json.dumps(moderate_param), encoding="utf8")
        # 获取结果
        resp = self.get_resp(self.post_text_url, moderate_json)
        return resp

    # 5、黑白名单
    """创建黑白名单库，注意：不用每次都执行，除非需要创建另一个库！！！
    ---黑名单库的可选类型：pornDetection 色情；violentTerrorism暴恐；political 涉政；lowQualityIrrigation 低质量灌水；contraband 违禁；advertisement 广告；uncivilizedLanguage 不文明用语
    --- lib_id 可以根据已有库id直接写固定值。"""

    # (1)创建黑名单库
    def creat_blacklist(self):
        # 黑名单词库创建业务参数
        blacklist_param = {"name": "黑名单词库1", "suggestion": "block", "category": "contraband"}
        blacklist_param_json = bytes(json.dumps(blacklist_param), encoding="utf8")
        resp = self.get_resp(self.post_blacklist, blacklist_param_json)
        return resp

    # (2)添加拦截词
    def addKeyWord(self, lib_id, word_list):
        addword_param = {"lib_id": lib_id, "word_list": word_list}
        addword_param_json = bytes(json.dumps(addword_param), encoding="utf8")
        resp = self.get_resp(self.addWordurl, addword_param_json)
        return resp

    # (3)创建白名单库
    def creat_whitelist(self):
        # 白名单词库创建业务参数
        whitelist_param = {"name": "白名单词库1"}
        whitelist_param_json = bytes(json.dumps(whitelist_param), encoding="utf8")
        resp = self.get_resp(self.post_whitelist, whitelist_param_json)
        return resp

    # (4)添加放行词
    def addwhiteKeyWord(self, lib_id, word_list):
        addwhiteword_param = {"lib_id": lib_id, "word_list": word_list}
        addwhiteword_param_json = bytes(json.dumps(addwhiteword_param), encoding="utf8")
        resp = self.get_resp(self.addWordurl, addwhiteword_param_json)
        return resp

    # (5)查询词库信息
    def selectLib(self, lib_id):
        selectLib_param = {"lib_id": lib_id}
        selectLib_param_json = bytes(json.dumps(selectLib_param), encoding="utf8")
        resp = self.get_resp(self.selectLibDetailurl, selectLib_param_json)
        return resp

    # (6)查询词库里面的关键词信息
    def selectLibDetail(self, lib_id):
        selectLibDetail_param = {"lib_id": lib_id, "return_word": "true"}
        selectLibDetail_param_json = bytes(json.dumps(selectLibDetail_param), encoding="utf8")
        resp = self.get_resp(self.selectLibDetailurl, selectLibDetail_param_json)
        return resp

    # (7)删除关键词
    def deletKeyWord(self, lib_id, delet_word_list):
        deletKeyWord_param = {"lib_id": lib_id, "word_list": delet_word_list}
        deletKeyWord_param_json = bytes(json.dumps(deletKeyWord_param), encoding="utf8")
        resp = self.get_resp(self.deletKeyWordurl, deletKeyWord_param_json)
        return resp

    # (8)删除词库
    def deletLib(self, lib_id):
        deletLib_param = {"lib_id": lib_id}
        deletLib_param_json = bytes(json.dumps(deletLib_param), encoding="utf8")
        resp = self.get_resp(self.deletLiburl, deletLib_param_json)
        return resp

    # (9)查询appid下面所有的词库列表
    def selectLibList(self):
        selectLibList = {}
        selectLibList_json = bytes(json.dumps(selectLibList), encoding="utf8")
        resp = self.get_resp(self.selectLiburl, selectLibList_json)
        return resp


if __name__ == "__main__":
    APPID = "c84e1ddb"
    API_SECRET = "YzNmOTRhNmUwMzlhNmE3NTk4NmIxYmU2"
    API_KEY = "7a1583c3190b83fe4d62573ee9cfbfc1"
    text = "作者：小飞飞，撰写于6月31日。想当年，他所带领的军队以锐不可挡之势，横扫大江南北，可以说是在父兄基业上既往开来，成就了一番伟业。原本偏安一隅的小国，从他的手中变成了十三个州，国人对这位领袖的敬意由然而生。威望的增加、权利的扩张丝毫没有改变他原有的样样子，他迈步走进岳楼，回忆起在湖北省张家界市的一段往事。那是一个薄雾蒙蒙的清晨，在急促行军途中他与一位素未谋面的人相逢，虽然之后并没有太多故事，却至今难以忘却，正当他的思绪陷入过往，忽然一阵震天的马蹄声夹杂着士兵的喧闹传来，报：“敌人来袭，我方战线危机，望将军火速驰援”。由于刚刚陷入过往的原因，他稍微愣了愣神，咆哮道：“大军听令，即刻出发”！军令如山。成群的士兵迅速从营房中跑出在校场上整齐队列，方阵如虹、战马昂首、刀枪如林、战旗迎风飘扬，将士身上的盔甲在阳光照射下，闪耀着金属的光泽。看着这支曾跟着他南征北战的队伍，他默默翻身登上战马，走在队伍最前面。营房外的道路两旁站满了欢送的百姓，大家希望将军能带领着军队，再次创造奇迹。"
    # 1、文本审核
    demo = TextModeration()
    moderate_resp = demo.text_moderate(text)
    print("\n文本审核结果：", moderate_resp)
    jsonObject = json.loads(moderate_resp)
    print("\nJSON：", jsonObject["data"]["result"]["suggest"])

    # 2、黑白名单
    # (1)创建黑名单库 得到lib_id
    # blacklist_resp = demo.creat_blacklist()
    # print("\n黑名单词库创建结果：", blacklist_resp)
    # lib_id = json.loads(blacklist_resp)["data"]["lib_id"]
    # print("lib_id:",lib_id)

    # (2)添加拦截词
    # word_list = ["傻缺", "蠢材"]
    # lib_id = "xxxxx"
    # add_resp = demo.addKeyWord(lib_id,word_list)
    # print("\n添加拦截词结果：", add_resp)

    # (3)创建白名单库 得到lib_id
    # whitelist_resp = demo.creat_whitelist()
    # print("\n白名单词库创建结果：", whitelist_resp)
    # lib_id = json.loads(whitelist_resp)["data"]["lib_id"]
    # print("lib_id:", lib_id)

    # (4)添加放行词
    # word_list = ["讯飞开放平台"]
    # # lib_id = "xxxxx"
    # add_resp = demo.addwhiteKeyWord(lib_id, word_list)
    # print("\n添加放行词结果：", add_resp)

    # (5)查询词库信息
    # lib_id = "xxxxx"
    # selectLib_resp = demo.selectLib(lib_id)
    # print("\n查询词库信息结果：", selectLib_resp)

    # (6)查询词库里面的关键词信息
    # lib_id = "xxxxx"
    # selectLibDetail_resp = demo.selectLibDetail(lib_id)
    # print("\n查询词库关键词信息结果：", selectLibDetail_resp)

    # (7)删除关键词
    # lib_id = "xxxxx"
    # delet_word_list = ["傻缺"]
    # deletKeyWord_resp = demo.deletKeyWord(lib_id,delet_word_list)
    # print("\n删除关键词结果：", deletKeyWord_resp)

    # (8)删除词库
    # lib_id = "xxxxx"
    # deletLib_resp = demo.deletLib(lib_id)
    # print("\n删除词库结果：", deletLib_resp)

    # (9)查询appid下面所有的词库列表
    # selectLibList_resp = demo.selectLibList()
    # print("\n查询appid下面所有的词库列表结果：", selectLibList_resp)


class XFYun:
    def __init__(self) -> None:
        pass

    def signature(self, signature, timestamp, rand):
        from config import XFYUN_AIUITOKEN

        tmp = []
        tmp.append(XFYUN_AIUITOKEN)
        tmp.append(rand)
        tmp.append(timestamp)
        # print(tmp)
        tmp.sort()
        # print(tmp)
        string = "".join(tmp)
        # print(string)
        digest = sha1(string.encode("utf-8")).hexdigest()
        if digest == signature:
            # print(digest, signature)
            digest = sha1(XFYUN_AIUITOKEN.encode("utf-8")).hexdigest()
            print(digest)
            return digest
        return "ERROR"

    def aiui(self, data):
        # question = (await request.body()).decode()
        # print(data)
        # print(b64decode(data['SessionParams']).decode())
        # content = b64decode(data["Msg"]["Content"])
        # print(content.decode())
        # qa.mqtt("xfyun/aiui", content)
        # digest = sha1(XFYUN_AIUITOKEN.encode("utf-8")).hexdigest()
        return ""
