"""
测试调用智能客服 API
模拟"别人的程序"调用你的接口
"""

import requests

BASE_URL = "http://127.0.0.1:8000"

def chat(message: str, user_id: str = "test_user"):
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": message, "user_id": user_id}
    )
    data = response.json()
    print(f"用户：{message}")
    print(f"助手：{data['reply']}")
    print(f"情绪：{data['emotion']} | 状态：{data['status']}")
    print()
    return data

# 测试对话
chat("你好，请问你们周末营业吗？")
chat("我要投诉！你们的产品太烂了！")
chat("刚才说了什么？", "another_user")

# 查看历史
response = requests.get(f"{BASE_URL}/history/test_user")
print(f"历史记录：{response.json()}")
