import pytest
from request_utils import send_request
from utils.asserts_utils import assert_status_code, assert_response_keys, assert_response_data
import uuid

#ORD_001:测试结算订单
def test_checkout_order(api_base_url, auth_headers):
    url = f"{api_base_url}orders/checkout"
    response = send_request("POST", url, headers=auth_headers)
    print(response.status_code)
    print(response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId", "orderDate", "totalAmount", "status"])
    

#ORD_002:测试查询订单列表
def test_get_order_list(api_base_url, auth_headers):
    url = f"{api_base_url}orders"
    response = send_request("GET", url, headers=auth_headers)
    #展示订单列表
    orders = response.json()
    for order in orders:
            print(f"订单ID：{order['orderId']}，订单日期：{order['orderDate']}，订单金额：{order['totalAmount']}，订单状态：{order['status']}")
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId","orderDate","totalAmount","status"])
    

#ORD_003:测试查询订单详情
def test_get_order_details(api_base_url, auth_headers, created_order):
    #使用夹具添加订单
    order_id = created_order
    assert order_id, "添加订单失败"
    #获取订单详情
    url = f"{api_base_url}orders/{order_id}"
    response = send_request("GET", url, headers=auth_headers)
    items = response.json().get("items")
    assert_status_code(response, 200)
    assert_response_keys(response, ['totalAmount', 'orderDate', 'items', 'status', 'orderId'])
    print(response.json())
   #items 是否为列表。商品 ID 是否存在。数量、价格、总价是否存在。商品名称是否存在。
    assert isinstance(items, list), "订单商品明细不是列表"
    for item in items:
       assert "productId" in item, "商品 ID 不存在"
       assert "quantity" in item, "数量不存在"
       assert "price" in item, "价格不存在"
       assert "totalPrice" in item, "总价不存在"
       assert "productName" in item, "商品名称不存在"

#ORD_004:测试查询订单状态
def test_get_order_status(api_base_url, auth_headers, created_order):
    #使用夹具创建订单
    order_id = created_order
    assert order_id, "创建订单失败"
    url = f"{api_base_url}orders/{order_id}/status"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId", "status"])

#ORD_005:测试修改订单
def test_update_order(api_base_url, auth_headers, created_order):
    #使用夹具创建订单
    order_id = created_order
    assert order_id, "创建订单失败"
    #修改订单
    url = f"{api_base_url}orders/{order_id}/status"
    payload = {
        "status": "CONFIRMED"
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId", "status"])
    #修改后再次查询订单状态，确保订单状态已被修改
    url = f"{api_base_url}orders/{order_id}/status"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId", "status"])
    assert response.json().get("status") == "CONFIRMED", "订单状态未修改"

#ORD_006:测试取消订单
def test_cancel_order(api_base_url, auth_headers):
    #1.获取库存大于0的商品，记录创建订单前的库存
    url = f"{api_base_url}products"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 200)
    products = response.json()
    assert products, "商品列表为空"
    product = None
    for p in products:
        if p.get("stockQuantity", 0) > 0:
            product = p
            break
    assert product, "获取库存大于0的商品失败"
    product_id = product.get("id")
    original_stock = product.get("stockQuantity")
    print("创建订单前商品库存：", original_stock)
    #2.添加商品到购物车
    url = f"{api_base_url}cart/add"
    payload = {
        "productId": product_id,
        "quantity": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 200)
    #3.创建订单（结算）
    url = f"{api_base_url}orders/checkout"
    response = send_request("POST", url, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId", "orderDate", "totalAmount", "status"])
    order_id = response.json().get("orderId")
    assert order_id, "创建订单失败"
    print("创建的订单ID：", order_id)
    #4.创建订单后查看商品库存，确认库存已被扣减
    url = f"{api_base_url}products/{product_id}"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 200)
    stock_after_order = response.json().get("stockQuantity")
    print("创建订单后商品库存：", stock_after_order)
    assert stock_after_order < original_stock, "创建订单后商品库存未扣减"
    #5.取消订单
    url = f"{api_base_url}orders/{order_id}/cancel"
    response = send_request("PUT", url, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId", "status"])
    #6.取消订单后再次查询订单状态，确保订单已被取消
    url = f"{api_base_url}orders/{order_id}/status"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["orderId", "status"])
    assert response.json().get("status") == "CANCELLED", "订单未取消"
    #7.取消订单后查看商品库存，确保库存已恢复原样
    url = f"{api_base_url}products/{product_id}"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 200)
    new_stock = response.json().get("stockQuantity")
    print("取消订单后商品库存：", new_stock)
    assert new_stock == original_stock, (
        f"商品库存未恢复原样，创建订单前库存：{original_stock}，取消订单后库存：{new_stock}"
    )

#ORD_007:异常测试：查询不存在的订单
def test_get_non_existent_order(api_base_url, auth_headers):
    order_id = 999999
    url = f"{api_base_url}orders/{order_id}"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 404)
    

#ORD_008:异常测试：未登录结算
def test_checkout_order_without_login(api_base_url):
    url = f"{api_base_url}orders/checkout"
    response = send_request("POST", url)
    assert_status_code(response, 403)
   

#ORD_009:异常测试：普通用户访问其他用户订单
def test_get_other_user_order(api_base_url, auth_headers, created_order):
    #创建其他用户
    url = f"{api_base_url}auth/register"
    payload = {
       "firstName": "string",
       "lastName": "string",
       "email": f"user{uuid.uuid4()}@example.com",
       "password": "stringst"
   }
    response = send_request("POST", url, payload=payload)
    email = payload.get("email")
    password = payload.get("password")
    #登录其他用户
    url = f"{api_base_url}auth/login"
    payload = {
        "email": email,
        "password": password
    }
    response = send_request("POST", url, payload=payload)
    other_auth_headers = {"Authorization": response.json().get("token")}
    #添加订单
    order_id = created_order
    assert order_id, "创建订单失败"
    #使用其他用户的token访问该订单
    response = send_request("GET", f"{api_base_url}orders/{order_id}", headers=other_auth_headers)
    assert_status_code(response, 403)
    
