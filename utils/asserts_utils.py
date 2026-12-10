def assert_status_code(response, expect_status):
    """检查 HTTP 响应状态码。"""
    assert response.status_code == expect_status, (
        f"状态码错误：预期 {expect_status}，"
        f"实际 {response.status_code}。"
    )


def assert_response_keys(response, expected_keys):
    """检查响应 JSON 是否包含预期字段。"""
    data = response.json()

    # 接口可能返回单个对象，也可能返回对象数组，统一按列表处理
    items = data if isinstance(data, list) else [data]
    expected_keys = set(expected_keys)

    for item in items:
        actual_keys = set(item.keys())

        assert expected_keys.issubset(actual_keys), (
            f"响应缺少字段，"
            f"预期字段：{expected_keys}，"
            f"实际字段：{actual_keys}"
        )

def assert_response_data(response, expected_data):
    """检查响应 JSON 中指定字段的值是否符合预期。"""
    actual_data = response.json()

    for key, value in expected_data.items():
        assert actual_data[key] == value, (
            f"响应字段 {key} 错误，"
            f"预期：{value}，"
            f"实际：{actual_data.get(key)}"
        )