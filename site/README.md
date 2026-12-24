# 落地页

`site/index.html` 是落地页，`site/buy.html` 是购买页。已部署到 GitHub Pages：

- 落地页：https://zzx28885888.github.io/ai-learning-doc/site/
- 根地址：https://zzx28885888.github.io/ai-learning-doc/

站点有三个入口：

1. 让人读到完整免费正文。
2. 介绍两档交付包，并按配置显示价格与购买入口。
3. 引导读者到 GitHub 关注更新和反馈。

## 1. 本地预览

在仓库根目录：

```bash
python -m http.server 8081
```

打开 http://127.0.0.1:8081/site/ 。

不要直接双击 `index.html`：`config.js`、`styles.css` 和免费阅读链接在 `file://` 下可能行为不一致。

## 2. 发布配置

编辑 `site/config.js`：

| 字段 | 说明 | 留空时 |
| --- | --- | --- |
| `freeReadUrl` | 免费全文地址 | 点击提示“地址未配置” |
| `githubUrl` | GitHub 仓库 | 所有 GitHub 入口隐藏 |
| `issuesUrl` | 新建 issue 的地址 | 反馈按钮隐藏 |
| `launchDate` / `paused` | 北京时间开售日 / 暂停全部档位 | 日期缺失时关闭购买 |
| `buyUrl` / `price` | 实战交付包 HTTPS 购买地址 / 正式售价（元） | 该档关闭购买 |
| `proBuyUrl` / `proPrice` | 专业版 HTTPS 购买地址 / 正式售价（元） | 该档关闭购买 |
| `showEarlyBird` / `earlyBirdPrice` | 启用早鸟价 / 实战交付包早鸟价（元） | 使用正式售价 |

两页共用同一配置。暂停时，购买页直达链接也不显示付款区、不加载收款码。已保存的二维码需在收款端单独处理。

付费内容不在这个公开站点：Java 线、生产级 capstone、扩展评测、部署清单和 review 材料放在私有交付仓库，核对订单后通过 QQ 或微信私聊发送对应档位的 ZIP。公开仓库只保留免费正文和基础示例。

## 2.1 命名与渠道

三档统一叫法，不要在文案里换词：

| 档位 | 名称 | 价格 |
| --- | --- | --- |
| 免费 | 免费正文 | ¥0 |
| 付费一 | 实战交付包 | 见落地页 |
| 付费二 | 专业版 | 见落地页 |

三档都包含同一本完整正文，差别在交付物、更新、答疑和 Java 线。

购买页使用微信收款，核对订单后通过 QQ 或微信私聊发包。

Pay via WeChat on the purchase page. After order verification, delivery is via private QQ or WeChat message.

改动静态文件后，更新引用页面对应的资源版本号。改动 `config.js` 时，同时更新落地页和购买页的配置版本号，发布后刷新生效。

## 3. 为什么不用邮箱名单

没有后端、没有表单服务时，硬做一个邮箱表单只会得到两种结果：

- 提交失败，读者以为页面坏了。
- 数据存在本地，没人维护。

所以现在用 GitHub Star / Watch 代替名单：想跟进的人会关注仓库，不想注册的人也能直接读免费版。等有了固定渠道，再加回邮箱或购买入口。

## 4. 部署到 GitHub Pages

仓库地址：https://github.com/zzx28885888/ai-learning-doc

1. 仓库必须是 **public**。GitHub 免费账户的私有仓库不支持 Pages。
2. 打开仓库 → Settings → Pages。
3. Source 选 `Deploy from a branch`。
4. 分支选 `master`，目录选 `/ (root)`。
5. 保存后等待 1–2 分钟。

访问：

- 落地页：https://zzx28885888.github.io/ai-learning-doc/site/
- 根地址：https://zzx28885888.github.io/ai-learning-doc/ （自动跳到落地页）
- 免费正文：https://zzx28885888.github.io/ai-learning-doc/AI入门到实战-独立开发者版.html

根目录的 `index.html` 现在只做跳转，不再直接打开书。读书请点落地页的“免费开始读”，或直接打开上面的正文地址。

## 5. 验证清单

- [ ] 手机上看一遍，按钮不溢出
- [ ] 免费阅读能打开
- [ ] GitHub 按钮能打开仓库
- [ ] “提反馈”能打开新 issue
- [ ] 购买按钮在未配置时滚到“关注更新”区
- [ ] 页脚许可链接能打开
- [ ] 暂停或未到开售日时，购买页直达链接也隐藏付款区
- [ ] 没有假 testimonials、假销量、假倒计时
- [ ] 两页售价一致，早鸟价只影响实战交付包

## 6. 不要做的事

- 不要写“包就业”“月入十万”。
- 不要伪造用户评价或销量。
- 不要用倒计时制造假紧迫感。
- 不要把免费版故意做残。
- 不要在没交付能力时收全款。
- 不要在渠道没定的时候假装“立即购买”。

## 7. 验证目标

按 `PUBLISHING.md` 的节奏：

- 先让 20–30 个真实读者读到免费版。
- 收集 10 条能落到章节/实验的反馈。
- 观察 GitHub Star、Issue、私信里有多少人主动问“什么时候能买”。
- 有 20 个明确意向再开卖；不到 20 个，先补内容和渠道。

落地页只是入口，真正的验证信号是：有人读完、跑完实验、愿意留下具体反馈，或者主动问价格。
