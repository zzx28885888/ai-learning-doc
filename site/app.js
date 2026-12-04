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
})();
