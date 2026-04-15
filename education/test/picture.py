#!/usr/bin/python
import os, sys

module = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + ""
sys.path.insert(0, module)

try:
    from fastapi.testclient import TestClient
    from main import app
except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

client = TestClient(app)


def test_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": True, "msg": "helloworld!!!"}
