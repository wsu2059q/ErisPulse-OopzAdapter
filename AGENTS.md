# ErisPulse-OopzAdapter 适配器开发事项

你必须遵守以下规则：

## 协议与兼容
- 1. 事件/动作/消息段遵循 OneBot12 基线；ErisPulse 共享扩展与平台扩展分层标注，规范见 SDK `docs/zh-CN/standards/`（standardization-guide / event-conversion / api-action-spec）
- 2. 入口点 `erispulse.adapter`：`oopz = OopzAdapter:OopzAdapter`；call_api 为路由表实现（_api_routes + _extension_routes），未实现标准动作返回 10002，平台真实失败透传原始错误码
- 3. 元动作 get_status/get_version/get_supported_actions 本地应答；send_message 经 Send DSL，call_api("send_message") 显式 10002
- 4. 平台扩展字段随适配器版本发布定义（名称、类型、语义、必填条件、不支持行为），不得让消费者读源码猜测
- 5. 兼容优先：旧方法签名、旧账户参数（account_id/_account_id 双兼容）、失败响应透传不得破坏；channel_id 等既有字段语义变更须走配置开关+迁移说明
- 6. 框架为软依赖：不声明 ErisPulse 硬依赖，运行时版本检测；新代码尽量兼容旧 ErisPulse（用到新 API 时注明最低版本）

## 代码与测试
- 7. 公共方法完整 docstring（:param/:return/:raises）与类型标注；注释只写客观事实，不写设计缘由与历史叙事
- 8. 修 bug 先有红测试；测试离线运行，禁止真实网络请求与读取用户 config；异常路径与正常路径同等对待
- 9. 行为参数（超时/重试/冷却）集中定义，不散落硬编码；凭据不落日志

## 文档与发布
- 10. 用户可感知变更更新 CHANGELOG.md 当前条目（净差异，不记过程）；platform-features.md 与实现同步
- 11. 版本号三处一致：pyproject.toml、包内 __version__、CHANGELOG；发布走本仓（wsu2059q/ErisPulse-OopzAdapter）GitHub Release 触发 python-publish.yml（PyPI trusted publishing）

## 提交信息
- 12. 一行主题：Conventional Commits 类型前缀 + 中文概述；禁括号副标题、禁过程状态注记；细节归 CHANGELOG；不读改自动生成文档