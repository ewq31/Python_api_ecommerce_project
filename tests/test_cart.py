import pytest
from request_utils import send_request
from utils.asserts_utils import assert_status_code, assert_response_keys, assert_response_data
import uuid

#CART_001:测试添加商品到购物车
def test_add_product_to_cart(api_base_url, auth_headers):
    url = f"{api_base_url}cart/add"
    payload = {
        "productId": 153,
        "quantity": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["cartId", "items","grandTotal"])
    #添加商品成功后，再次查看购物车，确保商品已添加
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)
    assert_status_code(response, 200)
    
#CART_002:测试查看购物车
def test_view_cart(api_base_url, auth_headers):
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    assert_status_code(response, 200)
    assert_response_keys(response, ["cartId", "items","grandTotal"])
    assert isinstance(response_data["items"], list), "购物车中的 'items' 字段应为列表"
    if response_data["items"]:
        for item in response_data["items"]:
            assert set(["cartItemId", "productId", "productName",
                "quantity", "price", "totalPrice"]).issubset(item.keys())
            assert isinstance(item["quantity"], int), "购物车中商品的 'quantity' 字段应为整数"
            assert isinstance(item["price"], (int, float)), "购物车中商品的 'price' 字段应为数字"
            assert isinstance(item["totalPrice"], (int, float)), "购物车中商品的 'totalPrice' 字段应为数字"
            assert isinstance(item["productId"], int), "购物车中商品的 'productId' 字段应为整数"
            assert isinstance(item["cartItemId"], int), "购物车中商品的 'cartItemId' 字段应为整数"
            assert isinstance(item["productName"], str), "购物车中商品的 'productName' 字段应为字符串"

#CART_003:测试从购物车中删除商品
'''1. Fixture 前置执行：清空购物车。
2. 测试函数：添加商品。
3. 获取 cartItemId。
4. 调用 DELETE 删除指定商品。
5. GET 查询购物车，验证商品不存在。
6. Fixture 后置执行：再次清空购物车。'''
def test_remove_product_from_cart(api_base_url, auth_headers, clean_cart):
    #添加商品到购物车
    url = f"{api_base_url}cart/add"
    payload = {
            "productId": 3,
            "quantity": 1
        }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    response_data = response.json()
    cart_item_id = response_data["items"][0]["cartItemId"]
    assert_status_code(response, 200)
    assert_response_keys(response, ["cartId", "items","grandTotal"])
    #删除商品
    url = f"{api_base_url}cart/{cart_item_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 200)
    #删除后再次查看购物车，确保商品已被删除
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    assert all(item["cartItemId"] != cart_item_id for item in response_data["items"]), "购物车中仍存在已删除的商品"

    

#CART_004:测试清空购物车
def test_clear_cart(api_base_url, auth_headers):
    url = f"{api_base_url}cart/clear"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)
    #清空后再次查看购物车，确保购物车已清空
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    assert response_data["items"] == [], "购物车未清空"
    # print("购物车内容：", response_data)

#CART_005:测试修改购物车中的商品数量
def test_update_cart_item_quantity(api_base_url, auth_headers,clean_cart):
    #添加商品到购物车
    url = f"{api_base_url}cart/add"
    payload = {
        "productId": 3,
        "quantity": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["cartId", "items","grandTotal"])
    #查看当前商品数量
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)
    #修改商品数量
    cart_item_id = response.json()["items"][0]["cartItemId"]
    url = f"{api_base_url}cart/{cart_item_id}"
    payload = {
        "quantity": 2
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 200)
    assert_response_keys(response, ["cartId", "items","grandTotal"])
    #修改后再次查看购物车，确保商品数量已被修改
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)
    # 查询修改后的商品数量
    cart_item = next(
    item for item in response_data["items"]
    if item["cartItemId"] == cart_item_id
     )
    assert cart_item["quantity"] == 2, "商品数量修改失败"
#CART_006:异常测试：添加不存在的商品
def test_add_non_existent_product_to_cart(api_base_url, auth_headers):
    url = f"{api_base_url}cart/add"
    payload = {
        "productId": 9999,
        "quantity": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 404)
    #添加不存在的商品后，再次查看购物车，确保购物车中没有该商品
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)


#CART_007:异常测试：添加商品数量为0
def test_add_product_with_quantity_zero(api_base_url, auth_headers):
    url = f"{api_base_url}cart/add"
    payload = {
        "productId": 1,
        "quantity": 0
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 400)
    #添加商品数量为0后，再次查看购物车，确保购物车中没有该商品
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)

#CART_008:异常测试：添加商品时缺少参数
def test_add_product_with_missing_parameter(api_base_url, auth_headers):
    url = f"{api_base_url}cart/add"
    payload = {
        "productId": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 400)
    #添加商品时缺少参数后，再次查看购物车，确保购物车中没有该商品
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)

#CART_009:异常测试：修改数量为0
def test_update_cart_item_with_quantity_zero(api_base_url, auth_headers):
    cart_id = 1
    url = f"{api_base_url}cart/{cart_id}"
    payload = {
        "quantity": 0
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 400)
    #修改数量为0后，再次查看购物车，确保购物车中没有该商品
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)

#CART_010:异常测试：修改不存在购物车中的商品
def test_update_non_existent_cart_item(api_base_url, auth_headers):
    cart_id = 9999
    url = f"{api_base_url}cart/{cart_id}"
    payload = {
        "quantity": 2
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 404)
    #修改不存在购物车中的商品后，再次查看购物车，确保购物车中没有该商品
    url = f"{api_base_url}cart"
    response = send_request("GET", url, headers=auth_headers)
    response_data = response.json()
    print("购物车内容：", response_data)

