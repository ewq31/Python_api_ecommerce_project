import pytest
from config.config import API_BASE_URL, API_HEADERS,ADMIN_EMAIL,ADMIN_PASSWORD
from request_utils import send_request


# 基础URL
@pytest.fixture
def api_base_url():
    return API_BASE_URL


# 请求头
@pytest.fixture
def api_headers():
    return API_HEADERS.copy()

# 管理员登录
@pytest.fixture
def auth_headers(api_headers, api_base_url):
    url = f"{api_base_url}auth/login"
    payload = {
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    }
    response = send_request("POST", url, payload=payload, headers=api_headers)
    assert response.status_code == 200, f"登录失败，状态码为：{response.status_code}，响应内容：{response.text}"
    token = response.json().get("token")
    assert token, "登录失败，没有获取到token"
    headers = api_headers.copy()
    headers["Authorization"] = f"Bearer {token}"
    return headers


# 创建订单
@pytest.fixture
def created_order(api_base_url, auth_headers, clean_cart):
    #获取商品id
    url = f"{api_base_url}products"
    response = send_request("GET", url, headers=auth_headers)
    assert response.status_code == 200, f"获取商品失败：{response.text}"
    products = response.json()
    assert products, "商品列表为空"
    #获取库存大于0的第一个商品id
    target_product = None
    for product in products:
      if product.get("stockQuantity") > 0:
        target_product = product.copy()
        break

    assert target_product, "没有库存大于0的商品"
    #保存商品id
    product_id = target_product.get("id")
    #保存原始库存
    original_stock = target_product.get("stockQuantity") 
    print("准备添加的商品ID：", product_id)
    assert product_id, "获取商品ID失败"
    #添加到购物车
    url = f"{api_base_url}cart/add"
    payload = {
        "productId": product_id,
        "quantity": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert response.status_code == 200, f"添加商品到购物车失败，状态码为：{response.status_code}，响应内容：{response.text}"
    #查看购物车商品
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    assert response.status_code == 200, f"查看购物车商品失败，状态码为：{response.status_code}，响应内容：{response.text}"
    cart_data = response.json()

    cart_items = cart_data.get("items", [])
    assert cart_items, "购物车为空"

    cart_product_ids = [
    item.get("productId")
    for item in cart_items
    ]

    assert product_id in cart_product_ids, (
    f"商品ID不匹配，"
    f"准备添加的商品ID：{product_id}，"
    f"购物车中的商品ID：{cart_product_ids}"
    )
    #创建订单
    url = f"{api_base_url}orders/checkout"
    response = send_request("POST", url, headers=auth_headers)
    assert response.status_code == 200, f"创建订单失败，状态码为：{response.status_code}，响应内容：{response.text}"
    order_id = response.json().get("orderId")
    assert order_id, "创建订单失败"
    yield order_id
    # 取消订单
    url = f"{api_base_url}orders/{order_id}/cancel"
    response = send_request("PUT", url, headers=auth_headers)
    assert response.status_code == 200, f"取消订单失败，状态码为：{response.status_code}，响应内容：{response.text}"
    # 查询订单状态，确认最终状态为CANCELLED
    url = f"{api_base_url}orders/{order_id}/status"
    response = send_request("GET", url, headers=auth_headers)
    assert response.status_code == 200, f"查询订单状态失败，状态码为：{response.status_code}，响应内容：{response.text}"
    assert response.json().get("status") == "CANCELLED", (
        f"订单未取消，订单ID：{order_id}，当前状态：{response.json().get('status')}"
    )

# 清空购物车
@pytest.fixture
def clean_cart(api_base_url, auth_headers):
    url = f"{api_base_url}cart/clear"
    response = send_request("DELETE", url, headers=auth_headers)
    assert response.status_code == 204, f"清空购物车失败，状态码为：{response.status_code}，响应内容：{response.text}"
    yield
    response = send_request("DELETE", url, headers=auth_headers)
    assert response.status_code == 204, f"清空购物车失败，状态码为：{response.status_code}，响应内容：{response.text}"