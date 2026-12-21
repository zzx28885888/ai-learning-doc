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
