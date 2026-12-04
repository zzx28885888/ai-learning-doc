(function () {
  const cfg = window.SITE_CONFIG || {};

  const freeLinks = [document.getElementById("free-read"), document.getElementById("free-read-2")];
  freeLinks.forEach((el) => {
    if (!el) return;
    if (cfg.freeReadUrl) {
      el.href = cfg.freeReadUrl;
    } else {
      el.addEventListener("click", (e) => {
        e.preventDefault();
        alert("免费阅读地址还没配置。");
      });
    }
  });

  const navGithub = document.querySelector("[data-github]");
  if (navGithub) {
    if (cfg.githubUrl) navGithub.href = cfg.githubUrl;
    else navGithub.classList.add("hidden");
  }

  document.querySelectorAll(".buy").forEach((el) => {
    if (cfg.buyUrl) {
      el.href = cfg.buyUrl;
      el.target = "_blank";
      el.rel = "noopener";
    } else {
      el.addEventListener("click", (e) => {
        e.preventDefault();
        document.getElementById("waitlist").scrollIntoView({ behavior: "smooth" });
        document.getElementById("waitlist-email").focus();
      });
    }
  });

  const form = document.getElementById("waitlist-form");
  const email = document.getElementById("waitlist-email");
  const msg = document.getElementById("waitlist-msg");

  function setMsg(text, isError) {
    msg.textContent = text;
    msg.className = "form-msg" + (isError ? " err" : "");
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const value = email.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
      setMsg("邮箱格式看起来不对。", true);
      return;
    }

    if (!cfg.waitlistEndpoint) {
      if (cfg.contactEmail) {
        const subject = encodeURIComponent("加入《AI 入门到实战》开售名单");
        const body = encodeURIComponent("邮箱：" + value + "\n来源：落地页");
        window.location.href = "mailto:" + cfg.contactEmail + "?subject=" + subject + "&body=" + body;
        setMsg("已打开邮件客户端，发送后即完成。");
      } else {
        setMsg("名单接口还没配置。请先读免费版，开售页上线后再来。", true);
      }
      return;
    }

    setMsg("提交中…");
    try {
      const resp = await fetch(cfg.waitlistEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ email: value, source: "landing-page" })
      });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      setMsg("已加入。开售时见。");
      form.reset();
    } catch (err) {
      setMsg("提交失败：" + err.message + "。稍后再试，或直接读免费版。", true);
    }
  });
})();
