import pytest
from request_utils import send_request
from utils.asserts_utils import assert_status_code, assert_response_keys, assert_response_data
import uuid
import random

#CATE_001:测试创建商品分类
def test_create_product_category(api_base_url, auth_headers):
    url = f"{api_base_url}categories"
    payload = {
        "name": f"测试商品分类{uuid.uuid4()}"
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 201)
    assert_response_keys(response, ["id", "name"])
    assert_response_data(response, payload)
    category = response.json()
    print("创建的商品分类：", category)

#CATE_002:测试获取所有商品分类
def test_get_all_product_categories(api_base_url, auth_headers):
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    categories = response.json()
    print("商品分类列表：", categories)
    assert isinstance(categories, list), "响应中的 'categories' 字段应为列表"
    assert_response_keys(response, ["id", "name"])

#CATE_003:测试根据指定商品分类获取商品信息
def test_get_products_by_category(api_base_url, auth_headers):
    url = f"{api_base_url}categories/1"
    response = send_request("GET", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    products = response.json()
    print("商品信息：", products)
    assert_response_data(response, products)
    assert len(products) > 0, "商品信息为空"
    assert_response_keys(response, ["id", "name"])

    

#CATE_004:测试修改商品分类
def test_update_product_category(api_base_url, auth_headers):
    #创建一个商品分类
    url = f"{api_base_url}categories"
    payload = {
        "name": f"测试商品分类{uuid.uuid4()}"
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    response_data = response.json()
    category_id = response_data["id"]
    url = f"{api_base_url}categories/{category_id}"
    payload = {
        "name": f"修改后的商品分类{uuid.uuid4()}"
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, ["id", "name"])
    assert_response_data(response, payload)
    category = response.json()
    print("修改后的商品分类：", category)
    assert category["name"] == payload["name"], "修改后的商品名称与预期不符"
    assert category["id"] == category_id, "修改后的商品ID与预期不符"
    #删除商品分类
    url = f"{api_base_url}categories/{category_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)
#CATE_005:测试删除商品分类
def test_delete_product_category(api_base_url, auth_headers):
    #创建一个商品分类
    url = f"{api_base_url}categories"
    payload = {
        "name": f"测试商品分类{uuid.uuid4()}"
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    response_data = response.json()
    id = response_data["id"]
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 201)
    #删除商品分类
    url = f"{api_base_url}categories/{id}"
    response = send_request("DELETE", url, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 204)
    assert response.text == "", "响应内容不为空"
    #测试删除成功后，再次查询该商品分类
    url = f"{api_base_url}categories/{id}"
    response = send_request("GET", url, headers=auth_headers)
    assert_status_code(response, 404)
    assert response.status_code == 404, "删除商品分类失败"
    

#CATE_006_001:异常测试：测试创建商品分类时，缺少参数
def test_create_product_category_without_name(api_base_url, auth_headers):
    #请求前的商品分类列表
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_before = categories
    url = f"{api_base_url}categories"
    payload = {}
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    assert_status_code(response, 400)
    assert_response_keys(response, ["message"])
    #创建商品分类失败后，查询该商品分类
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    #请求后的商品分类列表
    categories_after = categories
    assert categories_before == categories_after, "创建分类请求失败后，分类列表却发生了变化"
    
#CATE_006_002:异常测试：测试创建商品分类时，参数为空
def test_create_product_category_with_empty_name(api_base_url, auth_headers):
    #请求前的商品分类列表
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_before = categories
    url = f"{api_base_url}categories"
    payload = {
        "name": ""
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    assert_status_code(response, 400)
    assert_response_keys(response, ["message"])
    #创建商品分类失败后，查询该商品分类
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_after = categories
    assert categories_before == categories_after, "创建分类请求失败后，分类列表却发生了变化"

#CATE_006_003:异常测试：测试创建商品分类时，参数类型错误（非异常测试：参数类型错误，接口会自动将数字转换为字符串，商品分类仍能创建成功）
def test_create_product_category_with_invalid_name(api_base_url, auth_headers):
    url = f"{api_base_url}categories"
    Name = random.randint(100000000, 999999999)
    payload = {
        "name": Name
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    assert_status_code(response, 201)
    assert_response_keys(response, ["id", "name"])
    #创建商品分类成功后，删除该分类
    url = f"{api_base_url}categories/{payload['id']}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)
    ''' #创建商品分类失败后，查询该商品分类
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_after = categories
    assert categories_before == categories_after, "创建分类请求失败后，分类列表却发生了变化"
'''



#CATE_007:异常测试：测试修改商品分类时：参数为负数(非异常测试：参数为负数，接口会自动将数字转换为字符串，商品分类仍能修改成功)
def test_update_product_category_with_invalid_name_type(api_base_url, auth_headers):
     #请求前的商品分类列表
    '''url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_before = categories'''
    #创建商品分类
    url = f"{api_base_url}categories"
    payload = {
        "name": f"测试商品分类{uuid.uuid4()}"
    }
    response = send_request("POST", url, payload=payload, headers=auth_headers)
    response_data = response.json()
    category_id = response_data["id"]
    url = f"{api_base_url}categories/{category_id}"
    payload = {
        "name": -1
    }
    response = send_request("PUT", url, payload=payload, headers=auth_headers)
    print("状态码：", response.status_code)
    print("响应内容：", response.text)
    assert_status_code(response, 200)
    assert_response_keys(response, ["id","name"])
    #删除分类
    url = f"{api_base_url}categories/{category_id}"
    response = send_request("DELETE", url, headers=auth_headers)
    assert_status_code(response, 204)
    #修改商品分类失败后，查询该商品分类
    '''url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_after = categories
    assert categories_before == categories_after, "创建分类请求失败后，分类列表却发生了变化"'''

#CATE_008:异常测试：测试删除商品分类时：id不存在
def test_delete_product_category_with_invalid_id(api_base_url, auth_headers):
     #请求前的商品分类列表
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_before = categories
    url = f"{api_base_url}categories/9999999999"
    response = send_request("DELETE", url, headers=auth_headers)
    print("状态码：", response.status_code)
    assert_status_code(response, 404)
    assert_response_keys(response, ["message"])
    #删除商品分类失败后，查询该商品分类
    url = f"{api_base_url}categories/all"
    response = send_request("GET", url, headers=auth_headers)
    categories = response.json()
    categories_after = categories
    assert categories_before == categories_after, "删除分类请求失败后，分类列表却发生了变化"




    





    
