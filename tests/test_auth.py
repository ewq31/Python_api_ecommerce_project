import pytest
from request_utils import send_request
from utils.asserts_utils import assert_status_code, assert_response_keys, assert_response_data
import uuid

# AUTH-001：管理员登录成功
def test_login_success(api_base_url, api_headers):
    """AUTH-001：管理员登录成功"""
    # 1. 拼接请求地址
    url = f"{api_base_url}auth/login"

    # 2. 准备登录请求数据
    payload = {
    "email": "admin@gmail.com",
    "password": "Admin@123"
    }

    # 3. 发送 POST 请求
    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )
    print("请求地址：", response.url)


    # 4. 检查状态码
    assert_status_code(response, 200)

    # 5. 检查响应字段
    assert_response_keys(response, ["token"])

    # 6. 检查 Token 不为空
    assert response.json()["token"] != "", "Token 不能为空"

# AUTH-002：测试用户注册
def test_register_user(api_base_url, api_headers):
    url = f"{api_base_url}auth/register"
    unique_id = str(uuid.uuid4())
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "email": f"test_user_{unique_id}@example.com",
        "password": "TestPassword123"
    }

    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )

    assert_status_code(response, 201)
    assert_response_keys(response, ["id", "firstName", "lastName", "email","createdAt","role"])
    assert_response_data(response, {
        "firstName": payload["firstName"],
        "lastName": payload["lastName"],
        "email": payload["email"],
        "role": "CUSTOMER"
    })
    assert response.json()["id"] is not None
    assert "password" not in response.json()
# AUTH-003 异常测试：密码错误与邮箱未注册
def test_login_wrong_password(api_base_url, api_headers):
    url = f"{api_base_url}auth/login"

    payload = {
        "email": "admin@gmail.com",
        "password": "WrongPassword123"
    }

    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )
    print("请求地址：", response.url)
   


    response_data = response.json()

    assert_status_code(response, 401)

    assert response_data["status"] == 401

    assert response_data["message"] == "Invalid email or password."

    assert "token" not in response_data
# AUTH-004：异常测试：未注册邮箱登录
def test_login_unregistered_email(api_base_url, api_headers):
    url = f"{api_base_url}auth/login"

    payload = {
        "email": "not_exist_2026@example.com",
        "password": "TestPassword123"
    }

    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )

    print(f"请求地址：{url}")
  

    assert_status_code(response, 404)

    assert response.json()["status"] == 404



#AUTH-005 异常测试：重复注册用户
def test_register_existing_user(api_base_url, api_headers):
    url = f"{api_base_url}auth/register"
    payload = {
           "firstName": "Test",
           "lastName": "User",
           "email": "test_user_003@example.com",
           "password": "TestPassword123"
       }
    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )
    assert_status_code(response, 409)

#AUTH-006 异常测试测试用户密码长度不够
def test_register_short_password(api_base_url, api_headers):
    url = f"{api_base_url}auth/register"
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "email": "test_user_004@example.com",
        "password": "Test"
    }

    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )
    print("状态码：", response.status_code)
    print("响应头：", response.headers)
    print(response.json())
    assert response.json()["status"] == 400
    assert_status_code(response, 400)
    assert_response_keys(response, ["status", "message"])
    
#AUTH-007：异常测试：参数为空
@pytest.mark.parametrize("param_name, param_value", [
    ("firstName", ""),
    ("lastName", ""),
    ("email", ""),
    ("password", "")
], ids=[
    "firstName 为空",
    "lastName 为空",
    "email 为空",
    "password 为空"
])
def test_register_empty_params(api_base_url, api_headers, param_name, param_value):
    url = f"{api_base_url}auth/register"
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "email": "test_user_005@example.com",
        "password": "TestPassword123"
    }
    payload[param_name] = param_value
    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )
    assert_status_code(response, 400)
    assert_response_keys(response, ["status", "message"])

#AUTH-008：异常测试：邮箱格式错误
@pytest.mark.parametrize("invalid_email", [
    "abc",
    "abc@",
    "abc.com",
    "@example.com"
], ids=[
    "missing_at",
    "missing_domain",
    "missing_at_in_domain",
    "missing_local_part"
])
def test_register_invalid_email(api_base_url, api_headers, invalid_email):
    url = f"{api_base_url}auth/register"

    payload = {
        "firstName": "Test",
        "lastName": "User",
        "email": invalid_email,
        "password": "TestPassword123"
    }

    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )

    assert_status_code(response, 400)
    assert_response_keys(response, ["status", "message"])

#AUTH-009：密码长度边界值测试
@pytest.mark.parametrize("password, expected_status_code", [
    ("1234567", 400),
    ("12345678", 201),
    ("123456789", 201)
])
def test_register_password_length(api_base_url, api_headers, password, expected_status_code):
    url = f"{api_base_url}auth/register"
    unique_email = f"boundary_{uuid.uuid4().hex}@example.com"

    payload = {
        "firstName": "Test",
        "lastName": "User",
        "email": unique_email,
        "password": password
    }

    response = send_request(
        method="POST",
        url=url,
        payload=payload,
        headers=api_headers
    )
    assert_status_code(response, expected_status_code)
    if expected_status_code == 201:
        assert_response_keys(response, ["id", "firstName", "lastName", "email", "createdAt", "role"])
        assert response.json()["id"] > 0



