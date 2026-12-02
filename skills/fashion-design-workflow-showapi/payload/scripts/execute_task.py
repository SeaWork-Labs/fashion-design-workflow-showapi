#!/usr/bin/env python3
"""
电商-基于单品与模特设计元素生成预览图 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --prompt "时尚单品或模特设计需求描述"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    prompt: str,
    aspect_ratio: str = "1:1",
    mode: str = "sync"
) -> dict:
    """
    执行电商时尚单品/模特设计预览图生成任务

    Args:
        prompt: 用户时尚单品或模特设计需求（必填），一次仅限设计一个单品（成对产品视为一个）
        aspect_ratio: 图像宽高比，可选 1:1、3:4、4:3、16:9、9:16，默认 1:1
        mode: 调用模式 async 或 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 0. 入参校验与清洗
    if not prompt or not str(prompt).strip():
        raise ValueError("prompt 不能为空：请描述时尚单品或模特设计需求（一次仅限一个单品，成对产品视为一个）。")
    prompt = str(prompt).strip()

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6aa8dab73c51f23f0c030c52"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体
    payload = {
        "prompt": prompt,
        "aspect_ratio": aspect_ratio
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="电商-基于单品与模特设计元素生成预览图 - 执行任务")
    parser.add_argument("--prompt", "-p", required=True, help="用户时尚单品或模特设计需求（一次仅限一个单品）")
    parser.add_argument("--aspect-ratio", "-a", default="1:1", choices=["1:1", "3:4", "4:3", "16:9", "9:16"], help="图像宽高比，默认1:1")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync", help="使用异步模式")

    args = parser.parse_args()

    result = execute_task(
        prompt=args.prompt,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()