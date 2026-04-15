# Huashan

## Traccar

1. 接口 [http://121.40.62.119:8000](Milvus)
1. [http://121.40.62.119:3000](Milvus Insight)
1. Traccar 登陆 [http://dev.aigcsst.cn:8082](http://dev.aigcsst.cn:8082)， 数据上传：<http://dev.aigcsst.cn:5055>
1. MQTT mqtt://dev.aigcsst.cn Port 1883
1. Redis dev.aigcsst.cn 密码 0E8AAA08
1. MySQL dev.aigcsst.cn 用户: root, 密码: 0FA8F23DB326

#### Description

#### traccar 安装

```
mkdir -p /opt/traccar/
docker run  --rm  --entrypoint cat  traccar/traccar:latest  /opt/traccar/conf/traccar.xml > /opt/traccar/traccar.xml

docker run -d --restart always --name traccar --hostname traccar \
-p 8082:8082 -p 5023:5023 -p 5023:5023/udp -p 5055:5055 -p 5055:5055/udp \
-v /opt/traccar/logs:/opt/traccar/logs:rw -v /opt/traccar/traccar.xml:/opt/traccar/conf/traccar.xml:ro \
-v /opt/traccar/templates:/opt/traccar/templates/short \
-e TZ=Asia/Shanghai traccar/traccar:latest
```

#### Installation

#### Instructions

1. xxxx
2. xxxx
3. xxxx

#### Contribution

1. Fork the repository
2. Create Feat_xxx branch
3. Commit your code
4. Create Pull Request

#### Gitee Feature

1. You can use Readme\_XXX.md to support different languages, such as Readme\_en.md, Readme\_zh.md
2. Gitee blog [blog.gitee.com](https://blog.gitee.com)
3. Explore open source project [https://gitee.com/explore](https://gitee.com/explore)
4. The most valuable open source project [GVP](https://gitee.com/gvp)
5. The manual of Gitee [https://gitee.com/help](https://gitee.com/help)
6. The most popular members  [https://gitee.com/gitee-stars/](https://gitee.com/gitee-stars/)
