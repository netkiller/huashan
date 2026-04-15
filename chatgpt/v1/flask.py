#!/usr/bin/env python3
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-06-25
##############################################

import openai, sys, os, redis
import logging, logging.handlers
from chatgpt.v1.flask import Flask, request

logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="[%(asctime)s] %(levelname)-6s %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
openai.api_key = os.getenv("OPENAI_API_KEY")
logging.info("OPENAI_API_KEY configured: %s", bool(openai.api_key))
app = Flask(__name__)
cache = redis.Redis(host="localhost", port=6379, decode_responses=True)


@app.route("/echo")
def hello_world():
    return "Hello World!"


def chatgpt3(prompt):
    model = "text-davinci-003"
    response = openai.Completion.create(
        model=model,
        prompt=prompt,
        temperature=0,
        max_tokens=1500,
        top_p=1.0,
        frequency_penalty=0.0,
        presence_penalty=0.0,
    )
    return response["choices"][0]["text"].strip()


def chatgpt35(content):
    response = ""
    try:
        if cache.exists(content) == 1:
            response = cache.get(content)
            logging.info("Cache get: %s" % response)
        else:
            completion = openai.ChatCompletion.create(model="gpt-3.5-turbo", messages=[{"role": "user", "content": content}])
            logging.debug("ChatCompletion: %s" % completion)
            response = completion.choices[0].message.content
            cache.set(content, response)
            logging.info("Cache set: %s" % response)
    except Exception as err:
        logging.error(err)
        response = ""

    return response


@app.route("/query", methods=["post"])
def query():
    # print(request.data)
    text = request.values.get("query")
    if text:
        question = text
    else:
        question = request.data.decode("UTF-8", "strict")

    answer = chatgpt35(question)

    logging.info("question: %s" % question)
    logging.info("answer: %s" % answer)
    logging.info("-" * 50)
    return answer


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8080)
