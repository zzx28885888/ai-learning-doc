/**
 * 发布配置。
 * 购买信息不完整时保留关注入口，具体规则见 PUBLISHING.md。
 */
window.SITE_CONFIG = {
  // 免费全文阅读地址；默认指向仓库根目录的 HTML
  freeReadUrl: "../AI入门到实战-独立开发者版.html",

  // GitHub 仓库
  githubUrl: "https://github.com/zzx28885888/ai-learning-doc",

  // 反馈入口：新建 issue
  issuesUrl: "https://github.com/zzx28885888/ai-learning-doc/issues/new",

  // 北京时间到达开售日后，各档须同时配置 HTTPS 地址和正式售价（元）。
  launchDate: "2026-12-21",
  paused: false,
  buyUrl: "https://zzx28885888.github.io/ai-learning-doc/site/buy.html",
  price: 69,
  proBuyUrl: "https://zzx28885888.github.io/ai-learning-doc/site/buy.html",
  proPrice: 129,

  // 早鸟优惠仅用于实战交付包。
  earlyBirdPrice: null,
  showEarlyBird: false
};

function getSiteSale(cfg, now = Date.now()) {
  const date = cfg.launchDate;
  const start = Date.parse(date + "T00:00:00+08:00");
  const valid = typeof date === "string" && /^\d{4}-\d{2}-\d{2}$/.test(date) && Number.isFinite(start)
    && new Date(start + 8 * 3600000).toISOString().slice(0, 10) === date;
  const remaining = valid ? Math.ceil((start - now) / 86400000) : null;
  const money = value => Number.isFinite(value) && value > 0
    && Number.isSafeInteger(Math.round(value * 100)) && Math.round(value * 100) / 100 === value;

  function plan(tier, name, url, price) {
    let href = "";
    if (!cfg.paused && valid && remaining <= 0 && money(price)) {
      try {
        const link = new URL(url);
        if (link.protocol === "https:" && !link.username && !link.password) {
          link.searchParams.set("plan", tier);
          href = link.href;
        }
      } catch {
        // 无效购买地址时保留关注入口。
      }
    }
    const early = Boolean(href) && tier === "practice" && cfg.showEarlyBird === true
      && money(cfg.earlyBirdPrice) && cfg.earlyBirdPrice < price;
    return { name, href, price: early ? cfg.earlyBirdPrice : money(price) ? price : null,
      priceLabel: href ? (early ? "早鸟价" : "售价") : "意向价" };
  }

  const plans = {
    practice: plan("practice", "实战交付包", cfg.buyUrl, cfg.price),
    pro: plan("pro", "专业版", cfg.proBuyUrl, cfg.proPrice)
  };
  const selling = Object.values(plans).filter(item => item.href);
  let badge = "暂未开售";
  let status = "暂未开售，请勿提前付款。";
  if (cfg.paused) {
    badge = "暂停销售";
    status = "暂停销售，恢复时间请关注仓库公告。";
  } else if (remaining > 0) {
    badge = "即将开售";
    status = "预计 " + date + "（北京时间）开售，距开售还有 " + remaining + " 天。请勿提前付款。";
  } else if (selling.length) {
    badge = "开售中";
    status = selling.map(item => item.name).join("和") + "已于 " + date + " 开售。";
  }
  return { plans, badge, status };
}
