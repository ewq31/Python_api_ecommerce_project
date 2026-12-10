import requests
import logging

logger=logging.getLogger(__name__)
def send_request(
    method,
    url,
    params=None,
    payload=None,
    headers=None,
    timeout=5,
    check_status=False
):
    """统一发送 HTTP 请求。"""
    try:
        response = requests.request(
            method=method,
            url=url,
            params=params,
            json=payload,
            headers=headers,
            timeout=timeout
        )
    except requests.exceptions.Timeout:
        logger.error("请求超时: %s %s", method, url)
        raise
    except requests.exceptions.ConnectionError:
        logger.error("连接错误: %s %s", method, url)
        raise
    if check_status:
        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError:
            logger.exception("HTTP 状态码异常: %s %s", method, url)
            raise

    return response

