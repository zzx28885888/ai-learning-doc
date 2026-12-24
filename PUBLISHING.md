# 发布说明（公开版）

这个项目采用 **open-core**：

- **免费正文**：完整 14 章 + 6 附录，公开阅读，不删章。
- **基础代码**：`examples/` 和 `capstone/` 公开，代码 MIT。
- **付费内容**：分「实战交付包」和「专业版」两档，Java 线、生产级 capstone、扩展评测、部署清单、更新和答疑放在私有交付仓库。

开售状态和价格以落地页为准。购买页使用微信收款。

Check the landing page for availability and pricing. The purchase page accepts payment via WeChat.

- 在线阅读：https://zzx28885888.github.io/ai-learning-doc/
- 公开仓库：https://github.com/zzx28885888/ai-learning-doc

## 1. 免费版边界

免费版就是当前正文，不删章、不阉割实验。

- 文字：CC BY-NC-SA 4.0。
- 代码：MIT。
- 包含：完整正文、基础示例、基础 capstone、20 条 RAG 评测基线。
- 不包含：Java 并行线、生产级 capstone、扩展评测、部署清单、更新、答疑。
- 承诺：免费许可长期有效，不因收费版发布而收回。

## 2. 付费版边界

两档付费版都包含免费正文，不重复卖免费内容。

| 档位 | 内容 | 价格入口 |
| --- | --- | --- |
| 实战交付包 | 版本化交付包、扩展评测（50–100 条）、生产级 capstone、部署清单、12 个月更新、集中答疑 | 落地页 |
| 专业版 | 实战交付包 + Java 并行线 + 1 次代码 / 架构 review + 优先答疑 | 落地页 |

具体交付物：

- 扩展评测：更多问题、embedding / chunk / k 对比、延迟和成本。
- 生产级 capstone：数据库、异步、鉴权、额度、支付、可观测性。
- 部署与上线检查清单。
- 12 个月更新与集中答疑。
- 专业版额外的 Java 并行线（Spring AI / LangChain4j）和一次 review。

核对订单后，通过 QQ 或微信私聊发送所购档位的 ZIP。

After verifying the order, the ZIP for the purchased tier is sent privately via QQ or WeChat.

## 3. 许可

- 文字：CC BY-NC-SA 4.0，见 `LICENSE`。
- 公开代码：MIT，见 `LICENSE-CODE`。
- 付费内容：单独的商业许可，见私有仓库的 `LICENSE`。

公开仓库已经发布的 MIT 代码不会被收回，也不会被重新包装成“付费独占内容”。

## 4. 当前状态

- [x] 免费正文与 HTML 阅读版。
- [x] 13 个基础实验目录（00–12）。
- [x] 基础 capstone（DocQA MVP）。
- [x] 20 条 RAG 评测基线。
- [x] 落地页与 GitHub Pages。
- [x] 公开仓库与私有交付仓库分开。
- 两档网页开售状态以落地页为准，由 `site/config.js` 控制。
- [ ] Java 并行线。
- [ ] 生产级 capstone。
- [ ] 扩展评测。
- [ ] 封面 / PDF / 视频。

## 5. 不做什么

- 不承诺“包就业”“月入十万”。
- 不把同一份 PDF 换个封面当收费版。
- 不做复杂 DRM。
- 不承诺永久更新。
- 不把公开 MIT 代码锁起来再卖一遍。

## 落地页配置

落地页与购买页共用 `site/config.js`。改动后同步更新 `site/index.html` 和 `site/buy.html` 引用的 `config.js?v=`，发布后刷新页面生效，无需重启。本站购买页通过微信收款，核对订单后私发对应档位 ZIP。

- `launchDate` 默认为 null，填 YYYY-MM-DD，按访问者设备时间换算北京时间零点。未来日期显示剩余日数，空值或无效日期不开放购买。`paused` 默认 false，设为 true 优先暂停两档。落地页切回关注入口，直接打开购买页也不会显示付款区或加载收款码。此前保存的二维码仍需在收款端单独处理，外部购买平台需同步暂停。
- 实战交付包使用 `buyUrl` 和 `price`，专业版使用 `proBuyUrl` 和 `proPrice`。链接默认空字符串，须为 HTTPS，价格默认 null，单位元，正数且最多两位小数。到期后仅配置完整的档位显示购买，未开放的档位保留已配置的意向价，价格无效或缺失时显示「价格待定」。
- `showEarlyBird` 默认 false，设为 true 且 `earlyBirdPrice`（默认 null，单位元）符合售价格式并低于实战交付包售价时，替代该档展示价。优惠结束手动关闭。以上调整只适用于新购买，已有订单沿用下单时的约定。
- `issuesUrl` 默认指向公开仓库的新建议题页，留空隐藏反馈和意向入口。可在落地页地址后加 `?channel=douyin&content=S01`。渠道可选 douyin、bilibili、wechat、channels、xiaohongshu、zhihu，选题为 S 加 2 至 4 位数字。默认无标签，仅在打开表单时预填公开标题，不跟踪访问者。
