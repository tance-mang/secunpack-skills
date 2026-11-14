# 学习路径：Web 安全与漏洞原理

**适合对象：** 会基本电脑操作，希望理解网站请求和常见漏洞根因的初学者。  
**目标：** 理解 HTTP、Cookie/Session、SQL 注入与反射型 XSS，并能说明修复方式。  
**实验范围：** SecUnpack 自带本机教学应用，仅 `127.0.0.1:8787`。

## 学习成果

- 阅读基础 HTTP 请求与响应；
- 解释 Cookie 与 Session 的不同职责；
- 解释 SQL 注入根因；
- 说明参数化查询如何将 SQL 结构与数据分开；
- 解释反射型 XSS 根因；
- 说明输出编码为何需要考虑上下文；
- 对比修复前后并记录证据。

## 学习顺序

| 单元 | 主题 | 完成标准 |
|---|---|---|
| 01 | HTTP 请求与响应 | 指出方法、路径、头部、状态码和响应体 |
| 02 | Cookie 与 Session | 说清浏览器与服务器分别保存什么 |
| 03 | SQL 注入 | 解释输入为何影响 SQL 结构 |
| 04 | 参数化查询 | 说明数据与 SQL 语法分离的作用 |
| 05 | 反射型 XSS 与输出编码 | 解释浏览器为何解析未编码内容 |

## 启动实验

```bash
python learning-paths/web-security/labs/01-local-web-security/app/server.py
```

浏览器打开 `http://127.0.0.1:8787/`。不要改绑 `0.0.0.0`，不要部署或对外暴露。

## 学习方法

1. 用 `sec-explain` 先解释；
2. 阅读对应单元；
3. 在本机实验中观察；
4. 用 `sec-trace` 区分观察与推断；
5. 用 `sec-defend` 解释修复；
6. 用 `sec-challenge` 完成检查；
7. 用 `sec-report` 记录过程。

不要求先学 JavaScript、SQL、后端框架或 Kali Linux。
