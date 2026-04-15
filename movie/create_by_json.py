from movie import Movie
import time, logging


def main():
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

    voice = "aiwei"
    # voice = "zhiyuan"

    screenplay = {
        "jsonString": """
{
    "title": "黑金刚莲雾（一）",
    "synopsis": "在神秘的果实世界里，黑金刚莲雾以其独特的风采，自马来群岛穿越历史长河，在台湾屏东扎根，并经由改良焕发新生。其深红闪亮的外衣下，藏着令人陶醉的清新甘甜与脆嫩多汁，引领着一次味蕾的非凡探险。",
    "character": [],
    "sences": [
        {
            "subtitle": "第一幕：缘起马来，绽放台湾",
            "plot": "在遥远的马来群岛，莲雾以洋蒲桃之名静静生长，其果实在热带阳光下熠熠生辉。时光流转至17世纪，前荷兰人从爪哇将这份来自异域的馈赠引入台湾，最初仅作为庭院观赏与果园点缀，悄然落户于农家小院。而台湾屏东，以其得天独厚的自然条件，逐渐成为莲雾最为知名的故乡，孕育着这一果实的无限可能。"
        },
        {
            "subtitle": "第二幕：黑金刚的诞生，台湾之光",
            "plot": "在台湾省高雄的农业科研者手中，黑金刚莲雾应运而生，它是对传统屏东莲雾的一次华丽蜕变。作为黑钻石莲雾的杰出后裔，黑金刚不仅继承了家族的优良血统，更在果实大小与色泽上实现了飞跃。其果实略显硕大，表皮覆盖着深红且闪亮的光泽，如同宝石般诱人。近几年，这股黑色旋风迅速席卷国内，各大产地纷纷响应，竞相种植，黑金刚莲雾成为了果界的璀璨新星。"
        },
        {
            "subtitle": "第三幕：甜蜜而不腻，脆嫩满溢",
            "plot": "初尝黑金刚莲雾，那份甘甜如同清泉般缓缓流淌于舌尖，不同于其他品种的浓烈，它更像是稍淡一些的西瓜，清新脱俗，让人回味无穷。即便是连续品尝数个，那份甜意也绝不会让人生腻。更令人赞叹的是其内部结构，中心的海绵质极少，几乎整颗果实都是脆嫩可口，轻轻一咬，汁水四溢，带来前所未有的愉悦感受。这不仅是对味蕾的极致诱惑，更是对身心的一次清新洗礼。"
        },
        {
            "subtitle": "第四幕：果林探索，知识无限",
            "plot": "在探索黑金刚莲雾的奇妙之旅中，我们不禁思考，自然界的果实世界究竟还隐藏着多少未知的秘密？除了黑金刚莲雾，还有许多水果同样值得我们深入了解。例如，榴莲的浓郁芬芳背后，隐藏着怎样的种植智慧？芒果的甜蜜多汁，又是如何跨越千山万水，成为世界各地人们的心头好？每一种水果，都是大自然赋予的宝贵财富，它们不仅滋养了我们的身体，更丰富了我们的精神世界。让我们继续踏上这场果林探索之旅，去发现更多水果的奥秘与美好。"
        }
    ]
}
        """,
        # "style": "奇幻艺术",
        # "style": "彩色中国画",
        # "styles": "我的世界",
        "styles": "水彩",
        "sd": "(Watercolor painting){Watermelon,Uyghur clothing girl, Watermelon fields,Uyghur house}",
        # "sd":"(Minecraft style)",
        "voice": voice,
        "secondary": False,
    }

    apiUrl = f"http://localhost:8080"
    # apiUrl = f"https://dev.aigcsst.com"
    # apiUrl = f"https://api.aigcsst.com"

    session = None
    # session = "597c68b7-b908-4467-ba28-237ca2fff575"

    movie = Movie(apiUrl)
    if not session:
        session = movie.creation_by_json(screenplay)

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
    except KeyboardInterrupt as e:
        logging.error(e)
