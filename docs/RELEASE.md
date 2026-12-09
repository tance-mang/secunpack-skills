# 发布与回滚

本次为V0.4集成候选版，不声明全部第三方工具已实测。Python源码可直接双击启动，无云服务。release/secunpack-bridge-0.4.0.jar 是实际JDK21编译产物；SHA256见同目录清单。Gradle/JUnit及BurpGUI状态详见验收矩阵。

源码包可用 `git archive --format=zip -o SecUnpack-V0.4-source.zip HEAD` 生成，不打包研究数据库、work目录、凭据与原始个人证据。发布前运行全量Python测试；CI自动运行同一命令。CI配置存在不表示远端已通过。

Burp独立发布建议标签 burp-bridge-v0.4.0，GitHub Releases 上传JAR、哈希及安装说明。未通过真实GUI加载时必须标记预发布，不宣称Community/Professional具体发行版兼容。升级Montoya版本须重新构建及加载验收。本轮未自动创建正式Release。

升级前关闭服务、备份SQLite与源码；回滚同时恢复匹配版本的源码和数据库副本。

