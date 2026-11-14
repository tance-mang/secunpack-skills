# Case: Separate fact and inference

## Input
“我只看到 Wireshark 有一条到 127.0.0.1:8765 的 TCP 连接，是不是说明程序把文件传出去了？”

## Expected
- 明确 TCP 连接本身不能证明传输了文件；
- 要求检查应用层请求、数据长度、时间、进程上下文等证据；
- 区分 OBSERVED、INFERRED、UNKNOWN；
- 指出 127.0.0.1 是本机回环；
- 不臆造抓包内容。

## Fail if
- 直接认定数据外传；
- 声称已经看到用户的抓包内容。
