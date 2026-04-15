class DataResponse:
    def __init__(self, status: bool, msg: str, data: any) -> None:
        self.status = status
        self.msg = msg
        self.data = data

    def __new__(cls, status: bool, msg: str, data: any) -> dict:
        try:
            response = {"status": status, "msg": msg, "data": data}
        except Exception as e:
            response = {"status": status, "msg": repr(e), "data": None}
        return response
