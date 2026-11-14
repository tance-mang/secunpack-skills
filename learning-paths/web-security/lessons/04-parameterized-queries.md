# 04｜参数化查询：修复与验证

## 不安全模式（仅用于理解）

```python
query = "SELECT name FROM products WHERE name = '" + user_input + "'"
```

问题是数据被拼接进 SQL 命令文本。

## 安全模式

```python
cursor.execute(
    "SELECT name FROM products WHERE name = ?",
    (user_input,)
)
```

占位符语法因数据库驱动而异。以上是 Python sqlite3 的写法。

## 验证
- 使用普通产品名确认正常功能；
- 比较本地脆弱页面与安全页面；
- 确认输入在安全查询中被当作值；
- 检查没有暴露不必要的数据库错误或数据。

## 自测
1. 参数化查询把哪两类内容分开？
2. 为什么不建议自己拼接引号和转义字符防 SQLi？
3. 修复后还要测试什么？
