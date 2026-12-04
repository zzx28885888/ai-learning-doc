import argparse


def calculate(
    price: float,
    model_cost: float,
    infra_cost: float,
    payment_cost: float,
    free_cost: float,
    fixed_cost: float,
    cac: float,
    churn: float,
) -> dict:
    variable_cost = model_cost + infra_cost + payment_cost + free_cost
    gross_profit = price - variable_cost
    gross_margin = gross_profit / price if price else 0
    ltv = gross_profit / churn if churn else float("inf")
    payback_months = cac / gross_profit if gross_profit > 0 else float("inf")
    breakeven_users = fixed_cost / gross_profit if gross_profit > 0 else float("inf")
    return {
        "variable_cost": variable_cost,
        "gross_profit": gross_profit,
        "gross_margin": gross_margin,
        "ltv": ltv,
        "ltv_cac": ltv / cac if cac else float("inf"),
        "payback_months": payback_months,
        "breakeven_users": breakeven_users,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="一页 PRD 的单位经济计算")
    parser.add_argument("--price", type=float, default=99, help="月费")
    parser.add_argument("--model-cost", type=float, default=6, help="单用户月模型成本")
    parser.add_argument("--infra-cost", type=float, default=2, help="单用户月基础设施")
    parser.add_argument("--payment-cost", type=float, default=3, help="单用户月支付成本")
    parser.add_argument("--free-cost", type=float, default=6, help="免费用户成本分摊")
    parser.add_argument("--fixed-cost", type=float, default=10000, help="月固定成本")
    parser.add_argument("--cac", type=float, default=200, help="获客成本")
    parser.add_argument("--churn", type=float, default=0.05, help="月流失率，0.05 = 5%")
    args = parser.parse_args()

    r = calculate(
        args.price,
        args.model_cost,
        args.infra_cost,
        args.payment_cost,
        args.free_cost,
        args.fixed_cost,
        args.cac,
        args.churn,
    )

    print(f"定价：{args.price:.2f} 元/月")
    print(f"单用户可变成本：{r['variable_cost']:.2f} 元/月")
    print(f"单用户毛利：{r['gross_profit']:.2f} 元/月")
    print(f"毛利率：{r['gross_margin']:.1%}")
    print(f"LTV：{r['ltv']:.2f} 元")
    print(f"LTV / CAC：{r['ltv_cac']:.2f}")
    print(f"回本周期：{r['payback_months']:.1f} 个月")
    print(f"覆盖固定成本所需付费用户：{r['breakeven_users']:.0f} 人")

    print("\n压力测试：")
    for multiple in [1.5, 2.0, 3.0]:
        r2 = calculate(
            args.price,
            args.model_cost * multiple,
            args.infra_cost,
            args.payment_cost,
            args.free_cost,
            args.fixed_cost,
            args.cac,
            args.churn,
        )
        status = "仍为正" if r2["gross_profit"] > 0 else "已亏损"
        print(f"- 模型成本 × {multiple:.1f}：毛利 {r2['gross_profit']:.2f} 元/月，{status}")


if __name__ == "__main__":
    main()
