from movie import Movie
import time, logging


def main():
    # style = "Super Mario"
    # style = "Comic book"
    # style ="Anime"
    # "style": "RPG Fantasy Game",
    # "style": "Photographic",
    # "style": "Fantasy Art",
    # "style": "Alien",
    # style = "Nautical"
    style = "Horror"
    style = "Digital Art"
    style = "Gothic"
    style = "Legend of Zelda"
    # "style": "奇幻艺术",
    # "style": "印象派",
    # "style": "彩色中国画",
    # "style": "中国水墨画",
    # "style": "平面剪纸",
    # "style": "剪纸阴影盒",
    # "style": "堆叠剪纸",
    # "style": "剪纸拼贴",
    # "style": "美食摄影",
    # "style": "水彩",
    # "style": "点彩主义",
    # "style": "波普艺术",

    voice = ""
    # voice = "zhiyuan"

    screenplay = {
        "title": "黑金刚莲雾（六）",
        "backstory": "莲雾原来又名洋蒲桃、爪哇蒲桃、辇雾、琏雾、水翁果、水蒲桃、南无等",
        "character": "不要出现人物",
        # "character": "吴明珠：女士、教授、中国工程院院士、新疆农科院育种专家",
        # 运用优美的句子表达。
        "storyline": """
        第一幕、莲雾的老家在马来群岛，早在17世纪就由前荷兰人自爪哇引入，仅在台湾各地农家庭院及果园零星种植，台湾屏东是最有名的产地；
        第二幕、黑金刚莲雾由我国台湾省高雄黑钻石莲雾改良育成，原产我国台湾省屏东县，近几年国内产地大量种植。果实略大，有深红闪亮的光泽；
        第三幕、黑金刚比其他品种更甜，但那种甜并不浓烈，像是稍淡一些的西瓜，味觉上十分清爽，连吃几个也不会腻。黑金刚莲雾中心的海绵质很少，通体脆嫩，水分十足，咬起来颇有愉悦感；
        第四幕、你还知道那些水果知识吗？
        """,
        "sence": 4,
        "style": "立体主义",
        "voice": voice,
        "secondary": False,
        "sd": "(Bell Fruit,Wax apple、Java apple、Malay apple、Wax jumbo、Samarang rose apple)",
        "np": "(Lotus,Apple,Durian)",
    }

    apiUrl = f"http://localhost:8080"
    # apiUrl = f"https://dev.aigcsst.com"
    # apiUrl = f"https://api.aigcsst.com"

    session = None
    # session = "597c68b7-b908-4467-ba28-237ca2fff575"

    movie = Movie(apiUrl)
    if not session:
        session = movie.creation(screenplay)

    if session:
        while True:
            time.sleep(10)
            if movie.get(session):
                movie.download()
                movie.editing()
                movie.export()
                break


if __name__ == "__main__":
    try:
        main()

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
