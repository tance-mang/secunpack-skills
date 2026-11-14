# 02｜Cookie 与 Session

## 目标
解释浏览器 Cookie 与服务端 Session 的不同职责。

Cookie 是浏览器保存的一小段数据，浏览器按域、路径、过期时间和安全属性等规则，在后续请求中发送匹配的 Cookie。Session 是应用维护的会话状态。常见设计由服务器保存会话数据，浏览器持有随机会话标识符；实际实现可能不同。

- `HttpOnly`：限制普通页面脚本读取该 Cookie。
- `Secure`：限制 Cookie 通过安全连接发送。
- `SameSite`：控制跨站请求场景下 Cookie 的发送行为。

这些属性是纵深防御的一部分，单独设置某一项不代表整个会话安全。

## 本机观察
实验 `/session` 页面创建随机教学标识；`/session/status` 会让服务器根据 Cookie 查找对应的内存状态。它不是生产登录系统，不包含真实个人数据。本地 HTTP 环境未设置 Secure，生产环境应使用 HTTPS 并正确设置。

## 自测
1. Cookie 和 Session 是同一个东西吗？
2. HttpOnly 主要限制什么？
3. 为什么 Session ID 仍然需要保护？
