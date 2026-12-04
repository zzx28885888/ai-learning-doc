# 落地页

`site/` 是预售验证页，不是最终商品页。它的目标只有一个：判断有没有人愿意为实战包付钱。

## 1. 本地预览

在仓库根目录：

```bash
python -m http.server 8080
```

打开 http://127.0.0.1:8080/site/ 。

不要直接双击 `index.html`：`config.js`、`styles.css` 和免费阅读链接在 `file://` 下可能行为不一致。

## 2. 发布前必填

编辑 `site/config.js`：

| 字段 | 说明 | 留空时 |
| --- | --- | --- |
| `freeReadUrl` | 免费全文地址 | 默认指向仓库根目录 HTML |
| `githubUrl` | GitHub 仓库 / Pages | 对应入口隐藏 |
| `buyUrl` | 购买页（小报童 / 面包多 / Gumroad） | 购买按钮滚到名单表单 |
| `waitlistEndpoint` | 名单接口，接收 `{email, source}` JSON | 回退到 `contactEmail` |
| `contactEmail` | 兜底邮箱 | 显示“接口未配置” |
| `showEarlyBird` | 是否显示早鸟标记 | 保留 |

没有真实地址时，页面不会生成假链接；按钮会降级到名单表单。

## 3. 名单接口

推荐先用现成服务，不要自己写：

- Formspree：创建一个 form，把 endpoint 填到 `waitlistEndpoint`。
- Tally / Typeform：用它们的 webhook 或直接换成一个嵌入表单。
- 自建：任意接收 JSON POST 的接口即可。

如果服务要求表单编码而不是 JSON，改 `site/app.js` 里的 `fetch` 请求体即可。

## 4. 部署

### GitHub Pages

1. 把仓库推到 GitHub。
2. Settings → Pages → Source 选 `Deploy from a branch`。
3. 分支选 `main`，目录选 `/ (root)`。
4. 访问 `https://<user>.github.io/<repo>/site/`。

如果只想发布落地页，也可以新建一个仓库，把 `site/` 作为根目录。

### Netlify / Cloudflare Pages

- Build command：留空
- Publish directory：`site`
- 把 `site/` 直接拖进去也可以

## 5. 验证清单

- [ ] 手机上看一遍，按钮不溢出
- [ ] 免费阅读能打开
- [ ] 购买按钮在未配置时滚到名单表单
- [ ] 名单提交成功 / 失败都有提示
- [ ] 页脚许可链接能打开
- [ ] 没有假 testimonials、假销量、假倒计时
- [ ] 价格标注“计划价”，并写清退款规则

## 6. 不要做的事

- 不要写“包就业”“月入十万”。
- 不要伪造用户评价或销量。
- 不要用倒计时制造假紧迫感。
- 不要把免费版故意做残。
- 不要在没交付能力时收全款。

## 7. 验证目标

按 `PUBLISHING.md` 的节奏：

- 先让 20–30 个真实读者读到免费版。
- 收集 10 条能落到章节/实验的反馈。
- 再用早鸟价验证 20 份预售。
- 不到 20 份，先补内容和渠道，不要埋头做完整版。
