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
  setHref("[data-issues]", cfg.issuesUrl);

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

  document.querySelectorAll(".buy").forEach((el) => {
    if (cfg.buyUrl) {
      el.href = cfg.buyUrl;
      el.target = "_blank";
      el.rel = "noopener";
      return;
    }
    el.addEventListener("click", (e) => {
      e.preventDefault();
      const target = document.getElementById("follow");
      if (target) target.scrollIntoView({ behavior: "smooth" });
    });
  });

  // 开售占位处理（当前 launchDate / earlyBirdPrice 均为 null，占位隐藏）：
  // - launchDate 填后：#launch-badge 改为"开售中"，并在 #pricing 顶部显示开售公告条。
  // - earlyBirdPrice + showEarlyBird=true 填后：购买按钮价格区显示早鸟价取代意向价。
  // 未填时：badge 保持"开售待定"，price-note 写"还没开售、不收款"。
  const badge = document.getElementById("launch-badge");
  if (badge && cfg.launchDate) {
    badge.textContent = "开售中";
  }
})();
