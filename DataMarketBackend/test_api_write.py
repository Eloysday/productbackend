import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# 测试数据 - 模拟前端请求
test_data = {
    "company": "测试公司ABC",
    "phone": "18888888888",
    "email": "test@example.com",
    "transfer_method": "火山云",
    "industry": "物流",
    "delivery_time": "标准交付",
    "urgent_delivery_description": "",
    "comments": "测试订单",
    "service_type": "general",
    "is_labeled": "no",
    "agreedToTerms": True,
    "cartItems": [
        {
            "uid": "20260121H012_TEST",
            "id": "20260121H012_LUMOSSZ",
            "name": "将长方形毛巾折叠",
            "desc": [],
            "duration": 60,
            "operation_type": "two_hand",
            "demand_count": 100,
            "image": "https://data-market-qa.tos-cn-beijing.volces.com/20260121H012.png",
            "tags": ["双臂", "平动夹爪"],
            "l1l2Ids": ["家庭生活/物品取放与整理"],
            "status": 1,
            "operate_steps": [],
            "original_stock": 568,
            "selected": True,
            "showError": False,
            "itemPrice": "216.00"
        }
    ],
    "estimatedDataVolume": 0.01,
    "cartTotalPrice": "216.00",
    "deliveryFee": 10,
    "depositFee": 0,
    "finalTotalPrice": "226.00"
}

print("=== 测试 POST /api/inquiries 接口 ===")
print("请求数据:", test_data)
print()

response = client.post("/api/inquiries", json=test_data)

print("响应状态码:", response.status_code)
print("响应内容:", response.json())
print()

if response.status_code == 200:
    print("✅ 订单提交成功！")
    
    # 验证数据是否正确写入
    print("\n=== 验证数据 ===")
    order_no = response.json()["data"]["orderNo"]
    print("生成的订单号:", order_no)
    
    # 查询刚创建的订单
    query_response = client.get(f"/api/inquiries?orderNo={order_no}")
    print("查询响应:", query_response.json())
    
    if query_response.status_code == 200 and query_response.json()["data"]["total"] > 0:
        print("✅ 数据已正确写入数据库！")
    else:
        print("❌ 查询失败")
else:
    print("❌ 订单提交失败")