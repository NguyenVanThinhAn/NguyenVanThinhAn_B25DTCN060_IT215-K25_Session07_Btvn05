from fastapi import FastAPI, status, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse

app = FastAPI()

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]

def get_data_index(order_db, order_id):
    for i, data in enumerate(order_db):
        if data["id"] == order_id:
            return i
    return -1

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    error: Optional[Any]
    timestamp: str
    path: str

def create_response(status_code, message, data, error, path):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path=str(path)
    )

@app.delete("/orders/{order_id}")
def delete_order(order_id: int, request: Request):
    data_index = get_data_index(orders_db, order_id)
    
    if data_index >= 0:
        if orders_db[data_index]["status"] == "PENDING":
            orders_db[data_index]["status"] = "CANCELLED"
            return create_response(status.HTTP_200_OK, "Xóa thành công", orders_db[data_index], None, request.url.path)
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Không được xóa order")
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Id không tồn tại"
        )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    response = BaseResponse(
        status_code=exc.status_code,
        message="Failed",
        data=None,
        error=exc.detail,
        timestamp=datetime.now().isoformat(),
        path=request.url.path
    )

    return JSONResponse(
        status_code=response.status_code,
        content=response.model_dump()
    )

@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    response = create_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Internal server error",
        data=None,
        error=str(exc),
        path=request.url.path
    )

    return JSONResponse(
        status_code=response.status_code,
        content=response.model_dump()
    )