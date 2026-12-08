/**
 * 发布配置。
 * 留空的项会自动隐藏对应按钮，不会产生假链接。
 */
window.SITE_CONFIG = {
  // 免费全文阅读地址；默认指向仓库根目录的 HTML
  freeReadUrl: "../AI入门到实战-独立开发者版.html",

  // GitHub 仓库
  githubUrl: "https://github.com/zzx28885888/ai-learning-doc",

  // 反馈入口：新建 issue
  issuesUrl: "https://github.com/zzx28885888/ai-learning-doc/issues/new",

  // 实战交付包购买页。开售后填收款平台地址：淘宝店铺 URL / 抖音小店 URL / 独立购买页 URL。
  // 留空时购买按钮滚到"关注更新"区，本页不收款、不接支付。
  buyUrl: "",

  // 早鸟价。开售后填（如 59），设 showEarlyBird=true 时显示早鸟价取代意向价。
  // null 时早鸟价占位隐藏，购买按钮仍滚到关注区。
  earlyBirdPrice: null,

  // 开售日期。开售后填（如 "2026-12-14"），落地页显示开售公告 + 倒计时占位。
  // null 时开售公告占位隐藏，页面写"还没开售"。
  launchDate: null,

  // 是否显示"早鸟价"
  showEarlyBird: false
};
