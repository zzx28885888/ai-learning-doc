# API 指南

## 鉴权

所有 API 请求使用 Bearer Token：

```text
Authorization: Bearer nf_live_xxx
```

Token 在“设置 → API”中创建，只显示一次。

## 限流

- Free：每分钟 30 次请求
- Pro：每分钟 120 次请求
- Team：每分钟 600 次请求

超过限制返回 429，并带有 `Retry-After` 响应头。

## Webhook

Webhook 失败后最多重试 3 次，间隔分别为 1 分钟、5 分钟、30 分钟。仍失败则标记为 dead letter，可在后台手动重放。

## 版本

当前稳定版本为 v2。v1 已废弃，将于 2027-06-30 下线。
