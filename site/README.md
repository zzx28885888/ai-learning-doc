# 落地页

`site/` 是需求验证页，不是收款页。已部署到 GitHub Pages：

- 落地页：https://zzx28885888.github.io/ai-learning-doc/site/
- 根地址：https://zzx28885888.github.io/ai-learning-doc/

它目前只做三件事：

1. 让人读到完整免费正文。
2. 说明实战包计划包含什么、大概什么价。
3. 把愿意关注的人引到 GitHub，而不是收集邮箱或提前收钱。

## 1. 本地预览

在仓库根目录：

```bash
python -m http.server 8080
```

打开 http://127.0.0.1:8080/site/ 。

不要直接双击 `index.html`：`config.js`、`styles.css` 和免费阅读链接在 `file://` 下可能行为不一致。

## 2. 发布配置

编辑 `site/config.js`：

| 字段 | 说明 | 留空时 |
| --- | --- | --- |
| `freeReadUrl` | 免费全文地址 | 点击提示“地址未配置” |
| `githubUrl` | GitHub 仓库 | 所有 GitHub 入口隐藏 |
| `issuesUrl` | 新建 issue 的地址 | 反馈按钮隐藏 |
| `buyUrl` | 购买页（开售后才填） | 购买按钮滚到“关注更新”区 |
| `showEarlyBird` | 是否显示早鸟标记 | 保留 |

当前没有收款平台，所以 `buyUrl` 留空，页面明确写“未开售、不收款”。

付费内容不在这个公开站点：Java 线、生产级 capstone、扩展评测、部署清单和 review 材料放在私有交付仓库，买家通过平台或邀请获取。公开仓库只保留免费正文和基础示例。

改过 `styles.css` 或 `app.js` 后，记得把 `site/index.html` 里的 `?v=20261204` 改成新日期，否则浏览器或 GitHub Pages 缓存可能继续用旧文件。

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
- [ ] 页面明确写“未开售、不收款”
- [ ] 没有假 testimonials、假销量、假倒计时
- [ ] 价格标注“意向价”，不是最终售价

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
