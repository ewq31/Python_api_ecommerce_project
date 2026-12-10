import pytest
from request_utils import send_request
from utils.asserts_utils import assert_status_code, assert_response_keys, assert_response_data
import uuid

#PRO_001: 测试获取所有产品
def test_get_all_products(api_base_url, auth_headers):
    url = f"{api_base_url}products"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    products = response.json()
    print("产品列表：", products)
    #展示产品详情
    for product in products:
        print("产品ID：", product["id"])
        print("产品名称：", product["name"])
        print("产品描述：", product["description"])
        print("产品价格：", product["price"])
        print("产品库存：", product["stockQuantity"])
        print("产品图片：", product["imageUrl"])
        print("产品分类：", product["categoryName"])
        print("-" * 20)
    assert isinstance(products, list), "响应中的 'products' 字段应为列表"
    assert_response_keys(response, [
            "id",
            "name",
            "description",
            "price",
            "stockQuantity",
            "imageUrl",
            "categoryName"])
    
#PRO_002: 测试创建新产品
def test_create_product(api_base_url, auth_headers):
    url = f"{api_base_url}products"
    short_uuid_str = str(uuid.uuid4().hex[:5])
    payload = {
    "name": "测试商品"+short_uuid_str,
    "description": "用于自动化测试",
    "price": 99.9,
    "stockQuantity": 100,
    "imageUrl": "https://example.com/test.jpg",
    "categoryId": 2
}
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 201)
    assert_response_keys(response, ["id", "name", "description", "price", "stockQuantity", "imageUrl", "categoryName"])
    category = response.json()
    assert category["name"] == payload["name"], "响应中的 'name' 字段错误"
    assert category["price"] == payload["price"], "响应中的 'price' 字段错误"
    assert category["stockQuantity"] == payload["stockQuantity"], "响应中的 'stockQuantity' 字段错误"
    assert category["imageUrl"] == payload["imageUrl"], "响应中的 'imageUrl' 字段错误"
    assert category["description"] == payload["description"], "响应中的 'description' 字段错误"
    #删除创建的测试商品
    product_id = response.json()["id"]
    url = f"{api_base_url}products/{product_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)
    assert response.text == "", "响应内容不为空"
  
#PRO_003:商品详情查询
def test_get_product_details(api_base_url, auth_headers):
    url = f"{api_base_url}products/1"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, [
        "id",
        "name",
        "description",
        "price",
        "stockQuantity",
        "imageUrl",
        "categoryName"
    ])
    response_data = response.json()
    assert response_data["name"] == "string", "响应中的 'name' 字段错误"
    assert response_data["price"] == 1, "响应中的 'price' 字段错误"
    assert response_data["stockQuantity"] == 0, "响应中的 'stockQuantity' 字段错误"
    assert response_data["imageUrl"] == "string", "响应中的 'imageUrl' 字段错误"
    assert response_data["categoryName"] == "测试商品分类ef07aa2f-258d-4328-867e-d8595dd2f59d", "响应中的 'categoryName' 字段错误"
    assert response_data["description"] == "string", "响应中的 'description' 字段错误"


#PRO_004:测试商品修改
def test_update_product(api_base_url, auth_headers):
    #创建商品
    url = f"{api_base_url}products"
    short_uuid_str = str(uuid.uuid4().hex[:5])
    payload = {
        "name": "测试商品"+short_uuid_str,
        "description": "用于自动化测试",
        "price": 99.9,
        "stockQuantity": 100,
        "imageUrl": "https://example.com/test.jpg",
        "categoryId": 2
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 201)
    # 获取创建的商品ID
    product_id = response.json()["id"]
    # 更新商品
    url = f"{api_base_url}products/{product_id}"
    updata_name = "测试修改商品"+short_uuid_str
    payload = {
        "name": updata_name,
        "description": "用于自动化测试",
        "price": 99.9,
        "stockQuantity": 100,
        "imageUrl": "https://example.com/test.jpg",
        "categoryId": 2
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    print("商品ID：", product_id)
    print("更新状态码：", response.status_code)
    print("更新响应：", response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, [
        "id",
        "name",
        "description",
        "price",
        "stockQuantity",
        "imageUrl",
        "categoryName"
    ])
    # 删除商品
    url = f"{api_base_url}products/{product_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)
    assert response.text == "", "响应内容不为空"

#PRO_005:测试商品删除
def test_delete_product(api_base_url, auth_headers):
    #创建商品
    url = f"{api_base_url}products"
    short_uuid_str = str(uuid.uuid4().hex[:5])
    payload = {
    "name": "测试商品"+short_uuid_str,
    "description": "用于自动化测试",
    "price": 99.9,
    "stockQuantity": 100,
    "imageUrl": "https://example.com/test.jpg",
    "categoryId": 2
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    # 获取创建的商品ID
    product_id = response.json()["id"]
    # 删除商品
    url = f"{api_base_url}products/{product_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 204)
    assert response.text == "", "响应内容不为空"
    #查询商品是否还存在
    url = f"{api_base_url}products/{product_id}"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 404)

#PRO_006:测试商品搜索查询  报错
def test_search_products(api_base_url, auth_headers):
    search_query = "测试商品"
    url = f"{api_base_url}products/search"
    params = {"keyword": search_query}

    response = send_request(
    "GET",
    url,
    params=params,
    headers=auth_headers
  )
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, [
        "id",
        "name",
        "description",
        "price",
        "stockQuantity",
        "imageUrl",
        "categoryName"
    ])
#PRO_007:测试商品分页查询
def test_paginate_products(api_base_url, auth_headers):
    page = 1
    size = 10
    url = f"{api_base_url}products?page={page}&per_page={size}"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, [
        "id",
        "name",
        "description",
        "price",
        "stockQuantity",
        "imageUrl",
        "categoryName"
    ])

    

#PRO_008_01:测试商品分类查询
def test_get_products_by_category(api_base_url, auth_headers):
    category_id = 2

    # 分类名称会随测试数据变化，先从接口动态获取，避免硬编码过期
    categories_url = f"{api_base_url}categories/all"
    categories_response = send_request("GET", categories_url, headers=auth_headers)
    assert_status_code(categories_response, 200)
    categories = categories_response.json()
    category = next((item for item in categories if item["id"] == category_id), None)
    assert category is not None, f"分类 {category_id} 不存在"
    expected_category_name = category["name"]

    url = f"{api_base_url}products/category/{category_id}"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, [
        "id",
        "name",
        "description",
        "price",
        "stockQuantity",
        "imageUrl",
        "categoryName"
    ])
    response_data = response.json()
    assert isinstance(response_data, list), "响应中的 'products' 字段应为列表"
    for product in response_data:
        assert product["categoryName"] == expected_category_name, f"商品 {product['id']} 的分类名称不正确"
           


#PRO_008_02:测试商品分类下无商品时的查询
def test_get_products_by_empty_category(api_base_url, auth_headers):
    #创建一个新的分类
    url = f"{api_base_url}categories"
    payload = {
        "name": "测试分类989",
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 201)
    category_id = response.json()["id"]
    assert_status_code(response, 201)
    assert category_id, "创建分类失败"
    # 查询分类下的商品
    url = f"{api_base_url}products/category/{category_id}"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    response_data = response.json()
    assert isinstance(response_data, list), "响应中的 'products' 字段应为列表"
    assert len(response_data) == 0, "响应中的 'products' 列表应为空"
    #删除分类
    url = f"{api_base_url}categories/{category_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)

#PRO_008_03:测试查询不存在的商品分类
def test_get_products_by_nonexistent_category(api_base_url, auth_headers):
    category_id = 9999  # 假设这个分类ID不存在
    url = f"{api_base_url}products/category/{category_id}"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 404)
    assert_response_data(response, {"message": "Category not found."})

#PRO_009_01:创建商品参数校验,价格<=0
@pytest.mark.parametrize("price", [0, -1])
def test_create_product_with_priceis0(api_base_url, auth_headers,price):
    url = f"{api_base_url}products"
    payload = {
        "name": "测试商品",
        "description": "测试商品描述",
        "price": price,
        "stockQuantity": 100,
        "imageUrl": "https://example.com/test.jpg",
        "categoryId": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 400)
    

#PRO_009_02:创建商品参数校验,库存<0
@pytest.mark.parametrize("stockQuantity", [-1])
def test_create_product_with_stockQuantityis0(api_base_url, auth_headers,stockQuantity):
    url = f"{api_base_url}products"
    payload = {
        "name": "测试商品",
        "description": "测试商品描述",
        "price": 10,
        "stockQuantity": stockQuantity,
        "imageUrl": "https://example.com/test.jpg",
        "categoryId": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 400)

#PRO_009_03:创建商品参数校验：cetegoryId不存在
@pytest.mark.parametrize("categoryId", [9999])
def test_create_product_with_nonexistent_category(api_base_url, auth_headers,categoryId):
    url = f"{api_base_url}products"
    payload = {
        "name": "测试商品",
        "description": "测试商品描述",
        "price": 10,
        "stockQuantity": 100,
        "imageUrl": "https://example.com/test.jpg",
        "categoryId": categoryId
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 404)

#PRO_010_01:修改商品异常测试：不存在的id
def test_update_product_with_nonexistent_id(api_base_url, auth_headers):
    url = f"{api_base_url}products/9999"
    payload = {
        "name": "修改后的商品名称",
        "description": "修改后的商品描述",
        "price": 15,
        "stockQuantity": 50,
        "imageUrl": "https://example.com/modified.jpg",
        "categoryId": 1
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 404)

#PRO_010_02:修改商品异常测试：价格<=0  报错
def test_update_product_with_invalid_price(api_base_url, auth_headers):
    #创建一个商品
    url = f"{api_base_url}products"
    product_name=uuid.uuid4().hex
    payload = {
        "name": f"测试异常修改商品{product_name}",
        "description": "测试商品描述",
        "price": 10,
        "stockQuantity": 100,
        "imageUrl": "https://example.com/test.jpg",
        "categoryId": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    product_id = response.json()["id"]
    assert_status_code(response, 201)
    url = f"{api_base_url}products/{product_id}"
    payload = {
        "name": "修改后的商品名称",
        "description": "修改后的商品描述",
        "price": 0,  # 无效价格
        "stockQuantity": 50,
        "imageUrl": "https://example.com/modified.jpg",
        "categoryId": 1
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 400)
    #查询请求失败后商品数据有没有变化
    response = send_request("GET", f"{api_base_url}products/{product_id}", headers=auth_headers)
    assert_status_code(response, 200)
    response_data = response.json()
    assert response_data["name"] == f"测试异常修改商品{product_name}", "商品数据未修改"
    assert response_data["description"] == "测试商品描述", "商品数据未修改"
    assert response_data["price"] == 10, "商品数据未修改"
    assert response_data["stockQuantity"] == 100, "商品数据未修改"
    assert response_data["imageUrl"] == "https://example.com/test.jpg", "商品数据未修改"
    #删除商品
    url = f"{api_base_url}products/{product_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)
    


#PRO_010_03:修改商品异常测试：分类id不存在,实际返回409
def test_update_product_with_nonexistent_category(api_base_url, auth_headers):
    #创建一个商品
    url = f"{api_base_url}products"
    product_name=uuid.uuid4().hex
    payload = {
        "name": f"测试异常修改商品{product_name}",
        "description": "测试商品描述",
        "price": 10,
        "stockQuantity": 100,
        "imageUrl": "https://example.com/test.jpg",
        "categoryId": 1
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    assert_status_code(response, 201)
    product_id = response.json()["id"]
    url = f"{api_base_url}products/{product_id}"
    payload = {
        "name": "修改后的商品名称",
        "description": "修改后的商品描述",
        "price": 15,
        "stockQuantity": 50,
        "imageUrl": "https://example.com/modified.jpg",
        "categoryId": 9999  # 假设这个分类ID不存在
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 409)
    #查询请求失败后商品数据有没有变化
    response = send_request("GET", f"{api_base_url}products/{product_id}", headers=auth_headers)
    assert_status_code(response, 200)
    response_data = response.json()
    assert response_data["name"] == f"测试异常修改商品{product_name}", "商品数据发生变化"
    assert response_data["description"] == "测试商品描述", "商品数据发生变化"
    assert response_data["price"] == 10, "商品数据发生变化"
    assert response_data["stockQuantity"] == 100,"商品数据发生变化"
    #删除商品
    url = f"{api_base_url}products/{product_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)

#PRO_010_04:修改商品异常测试：删除不存在的商品
def test_delete_nonexistent_product(api_base_url, auth_headers):
    product_id = 9999  # 假设这个商品ID不存在
    url = f"{api_base_url}products/{product_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 404)




