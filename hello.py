"""
FastAPI 第一课：最简单的接口
"""

from fastapi import FastAPI

# 创建应用
app = FastAPI(title="我的第一个 API")


# 定义一个接口
@app.get("/")
def read_root():
    """访问 http://127.0.0.1:8000 时返回这个"""
    return {"message": "Hello, FastAPI!"}


@app.get("/hello/{name}")
def say_hello(name: str):
    """访问 http://127.0.0.1:8000/hello/小明 时返回这个"""
    return {"message": f"你好, {name}!"}


@app.get("/add")
def add(a: int, b: int):
    """访问 http://127.0.0.1:8000/add?a=1&b=2 时返回这个"""
    return {"result": a + b}
