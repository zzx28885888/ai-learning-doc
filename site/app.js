(function () {
  const cfg = window.SITE_CONFIG || {};

  function setHref(selector, url) {
    document.querySelectorAll(selector).forEach((el) => {
      if (url) {
        el.href = url;
      } else {
        el.classList.add("hidden");
      }
    });
  }

  setHref("[data-github]", cfg.githubUrl);
  const params = new URLSearchParams(location.search);
  const source = params.get("channel");
  const content = params.get("content");
  const channels = ["douyin", "bilibili", "wechat", "channels", "xiaohongshu", "zhihu"];
  function issueLink(template, label) {
    if (!cfg.issuesUrl) return "";
    const url = new URL(cfg.issuesUrl);
    url.searchParams.set("template", template);
    const tags = [label];
    if (channels.includes(source)) tags.push(source);
    if (/^S[0-9]{2,4}$/.test(content)) tags.push(content);
    url.searchParams.set("title", tags.map(tag => "[" + tag + "]").join("") + " ");
    return url.href;
  }
  setHref("[data-issues]", issueLink("feedback.md", "反馈"));
  setHref("[data-interest]", issueLink("purchase-interest.md", "意向"));

  document.querySelectorAll("#free-read, #free-read-2").forEach((el) => {
    if (cfg.freeReadUrl) {
      el.href = cfg.freeReadUrl;
    } else {
      el.addEventListener("click", (e) => {
        e.preventDefault();
        alert("免费阅读地址还没配置。");
      });
    }
  });

  const byId = id => document.getElementById(id);
  const sale = typeof getSiteSale === "function" ? getSiteSale(cfg) : null;
  if (!sale) return;

  for (const [tier, plan] of Object.entries(sale.plans)) {
    const button = byId(tier + "-buy");
    if (plan.href) {
      button.href = plan.href;
      button.target = "_blank";
      button.rel = "noopener";
      button.textContent = "前往购买";
    } else if (cfg.paused) {
      button.textContent = "关注恢复通知";
    }
    const label = document.createElement("small");
    label.textContent = plan.priceLabel;
    byId(tier + "-price").replaceChildren(plan.price === null ? "价格待定" : "¥" + plan.price + " ", label);
  }

  byId("launch-badge").textContent = sale.badge;
  if (sale.plans.practice.href && sale.plans.pro.href) {
    document.querySelector("[data-interest]").classList.add("hidden");
  }
  byId("sale-note").textContent = sale.status;
  byId("sale-answer").textContent = sale.status;
  document.querySelector(".hero-note").textContent = "完整正文免费阅读。" + sale.status;
})();
