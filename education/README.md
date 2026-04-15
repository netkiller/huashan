#

基础设施层：通用的大模型底座
垂直领域层：基于大模型底座+领域场景数据微调形成更强垂直能力
应用层：基于前两者，瘦前端的方式提供多样化应用体验

# 接口

```
https://api.aigcsst.com/v1/education/picture?sentence=画一张小老鼠

curl 'https://admin:admin@api.aigcsst.com/v1/education/picture/mock?sentence=test&image=https://img.zcool.cn/community/015a935d30715ca80120695c0774dc.jpg@1280w_1l_2o_100sh.jpg'
```
