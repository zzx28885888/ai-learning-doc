"""实验 00：用同一个问题检查本机聊天接口，仅依赖 Python 标准库。"""

import argparse
import json
import os
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def chat(provider, prompt, timeout=180):
    if provider not in ("strata", "ollama"):
        raise ValueError("只支持 strata 或 ollama")
    strata = provider == "strata"
    if strata:
        base = os.getenv("STRATA_BASE_URL", "").strip().rstrip("/")
        model = os.getenv("STRATA_MODEL", "").strip()
        if not base or not model:
            raise ValueError("请按当前服务填写 STRATA_BASE_URL 和 STRATA_MODEL")
        path = "/chat/completions"
    else:
        base = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").strip().rstrip("/")
        model = os.getenv("CHAT_MODEL", "qwen3:8b").strip()
        path = "/api/chat"

    url = urlsplit(base)
    if (url.scheme not in {"http", "https"} or url.hostname not in {"127.0.0.1", "localhost", "::1"}
            or url.username is not None or url.query or url.fragment or not model):
        raise ValueError("请使用本机回环地址，不要在地址中附带凭据，模型名不能为空")
    if url.path != ("/v1" if strata else ""):
        raise ValueError("Strata 兼容基址应以 /v1 结尾，Ollama 原生基址不带路径")

    data = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False}
    if strata:
        data["temperature"] = 0
    else:
        data["options"] = {"temperature": 0}
    headers = {"Content-Type": "application/json"}
    if strata and os.getenv("STRATA_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["STRATA_API_KEY"]
    request = Request(base + path, data=json.dumps(data).encode(), headers=headers)
    # 本机练习不经过系统代理，也不把请求转发到重定向地址。
    client = build_opener(ProxyHandler({}), NoRedirect())
    with client.open(request, timeout=timeout) as response:
        result = json.load(response)
    try:
        message = result["choices"][0]["message"] if strata else result["message"]
        text = message["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError("响应结构不符，请核对服务类型和接口") from exc
    if not isinstance(text, str) or not text.strip():
        raise ValueError("回答为空，请检查模型状态和输出限制")
    return text.strip()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=["strata", "ollama"])
    parser.add_argument("--budget", action="store_true", help="使用附录 C 的差旅核算题")
    args = parser.parse_args()
    prompt = ("三人四天，每人每天120元。只返回JSON，amount为总额整数，currency为CNY。"
              if args.budget else "制度规定北京每晚住宿上限为 600 元。住两晚，合计上限是多少？请只给金额。")
    try:
        print(chat(args.provider, prompt))
    except HTTPError as error:
        parser.exit(1, f"HTTP {error.code}，请核对路径、认证和模型标识。\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"调用失败：{error}\n")
