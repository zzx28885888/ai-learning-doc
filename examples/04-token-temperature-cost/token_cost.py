import argparse

import tiktoken


def tokens(text: str, encoding: str = "cl100k_base") -> list[str]:
    enc = tiktoken.get_encoding(encoding)
    return [enc.decode([i]) for i in enc.encode(text)]


def cost(
    input_tokens: int,
    output_tokens: int,
    calls: int,
    input_price_per_million: float,
    output_price_per_million: float,
) -> dict:
    input_cost = input_tokens * calls / 1_000_000 * input_price_per_million
    output_cost = output_tokens * calls / 1_000_000 * output_price_per_million
    return {
        "input_cost": input_cost,
        "output_cost": output_cost,
        "total": input_cost + output_cost,
        "per_call": (input_cost + output_cost) / calls if calls else 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="看 token 切法并计算调用成本")
    parser.add_argument("--input-tokens", type=int, default=2000)
    parser.add_argument("--output-tokens", type=int, default=800)
    parser.add_argument("--calls", type=int, default=1000)
    parser.add_argument("--input-price", type=float, default=10.0, help="元 / 百万 input token")
    parser.add_argument("--output-price", type=float, default=30.0, help="元 / 百万 output token")
    args = parser.parse_args()

    texts = [
        "Hello, world!",
        "我喜欢吃苹果。",
        "Transformer 是一种神经网络结构。",
    ]
    print("| 文本 | token 数 | 切法 |")
    print("| --- | --- | --- |")
    for text in texts:
        parts = tokens(text)
        print(f"| {text} | {len(parts)} | {' / '.join(repr(p) for p in parts)} |")

    result = cost(
        args.input_tokens,
        args.output_tokens,
        args.calls,
        args.input_price,
        args.output_price,
    )
    print("\n成本估算：")
    print(f"输入：{args.input_tokens} token × {args.calls} 次 × {args.input_price} 元/百万 = {result['input_cost']:.2f} 元")
    print(f"输出：{args.output_tokens} token × {args.calls} 次 × {args.output_price} 元/百万 = {result['output_cost']:.2f} 元")
    print(f"合计：{result['total']:.2f} 元，单次：{result['per_call']:.4f} 元")


if __name__ == "__main__":
    main()
