#!/usr/bin/env python3
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-10-07
##############################################
import os
import openai

# from openai import request
# from requests import request

openai.api_key = os.getenv("OPENAI_API_KEY", "")

question = "netkiller 陈景峰是谁？他写了那些电子书？"

response = openai.ChatCompletion.create(
    # model="gpt-3.5-turbo",
    model="gpt-4",
    messages=[{"role": "user", "content": question}],
    temperature=1,
    stream=True,
)

print(f"问题：{question}")

for chunk in response:
    content = chunk["choices"][0].get("delta", {}).get("content")
    if content is not None:
        print(content, end="")

print()

# openai.organization = "YOUR_ORG_ID"
# response = openai.ChatCompletion.create(model="gpt-3.5-turbo", max_tokens=128, temperature=0.5, messages=[{"role": "user", "content": "我叫做 oxxo"}, {"role": "assistant", "content": "原來你是 oxxo 呀"}, {"role": "user", "content": "請問我叫什麼名字？"}])
#

api_response = openai.ChatCompletion.create(model="gpt-3.5-turbo", messages=request.ctx.session["message"], temperature=1, stream=True)

response = await request.respond(content_type="text/event-stream")
answer = ""
for part in api_response:
    finish_reason = part["choices"][0]["finish_reason"]
    if "content" in part["choices"][0]["delta"]:
        content = part["choices"][0]["delta"]["content"]
        answer += content
        content = content.replace("\n", "<br>")  # 将换行替换为<br>，用于前端显示。
        await response.send(f"data: {content}\n\n")  # 使用 Server-Sent Events (SSE) 格式发送数据
    elif finish_reason:
        await response.send(f"event: end\ndata: {answer}\n\n")
