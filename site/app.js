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
  const day = 86400000;
  const date = cfg.launchDate;
  const start = Date.parse(date + "T00:00:00Z");
  const valid = /^\d{4}-\d{2}-\d{2}$/.test(date) && Number.isFinite(start)
    && new Date(start).toISOString().slice(0, 10) === date;
  const remaining = Math.ceil((start - Date.now() - 8 * 3600000) / day);
  const ready = valid && remaining <= 0 && !cfg.paused;
  const money = value => Number.isFinite(value) && value > 0
    && Number.isSafeInteger(Math.round(value * 100)) && Math.round(value * 100) / 100 === value;

  function enable(tier, url, price) {
    if (!ready || !money(price)) return false;
    try {
      const link = new URL(url);
      if (link.protocol !== "https:" || link.username || link.password) return false;
      link.searchParams.set("plan", tier);
      const button = byId(tier + "-buy");
      button.href = link.href;
      button.target = "_blank";
      button.rel = "noopener";
      button.textContent = "前往购买";
    } catch {
      return false;
    }
    const early = tier === "practice" && cfg.showEarlyBird === true
      && money(cfg.earlyBirdPrice) && cfg.earlyBirdPrice < price;
    const label = document.createElement("small");
    label.textContent = early ? "早鸟价" : "售价";
    byId(tier + "-price").replaceChildren("¥" + (early ? cfg.earlyBirdPrice : price) + " ", label);
    return true;
  }

  const practice = enable("practice", cfg.buyUrl, cfg.price);
  const pro = enable("pro", cfg.proBuyUrl, cfg.proPrice);
  let status;
  if (cfg.paused) {
    status = "暂停销售，恢复时间请关注仓库公告。";
    byId("launch-badge").textContent = "暂停销售";
    for (const tier of ["practice", "pro"]) byId(tier + "-buy").textContent = "关注恢复通知";
  } else if (valid && remaining > 0) {
    status = "预计 " + date + "（北京时间）开售，距开售还有 " + remaining + " 天。请勿提前付款。";
    byId("launch-badge").textContent = "即将开售";
  } else if (practice || pro) {
    const name = practice && pro ? "实战交付包和专业版" : practice ? "实战交付包" : "专业版";
    status = name + "已于 " + date + " 开售。请在购买页核对价格、交付内容和退款规则。";
    byId("launch-badge").textContent = practice ? "开售中" : "暂未开售";
    if (practice && pro) document.querySelector("[data-interest]").classList.add("hidden");
  }
  if (status) {
    byId("sale-note").textContent = status;
    byId("sale-answer").textContent = status;
    document.querySelector(".hero-note").textContent = "完整正文免费阅读。" + status;
  }
})();
