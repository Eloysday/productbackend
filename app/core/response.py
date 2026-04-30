from typing import Any, Optional

def successResponse(data: Any = None, msg: str = "操作成功", code: int = 0):
    return {
        "code": code,
        "msg": msg,
        "data": data
    }

def errorResponse(msg: str = "操作失败", code: int = 500):
    return {
        "code": code,
        "msg": msg,
        "data": None
    }
