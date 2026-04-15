#!/usr/bin/python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"msg": "Hello World"}


# from fastapi import FastAPI, Form

# # from starlette.requests import Request
# from starlette.responses import Response
# from starlette.testclient import TestClient

# app = FastAPI()


# @app.post("/form")
# async def login(username: str = Form(), password: str = Form()):
#     return {"username": username, "password": password}


# if __name__ == "__main__":
#     import uvicorn

#     uvicorn.run(app=app, host="127.0.0.1", port=8000)
#     # uvicorn.run(app='main:app', host="127.0.0.1", port=8000, reload=True, debug=True)


# @app.post("/form")
# async def json(item: dict):
#     return item

# client = TestClient(app)
# data = {"username": "netkiller", "password": "123456"}
# response = client.post("/form", data=data)
# print(response.content.decode())
