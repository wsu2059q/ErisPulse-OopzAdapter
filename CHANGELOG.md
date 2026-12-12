# 更新日志

## [0.1.6] - 2026-12-12

- sdist 完整打包 `tests/`（含 `__init__.py`、`conftest.py` 与夹具）：从 sdist 安装后包内测试可自洽收集运行，不再因缺少包初始化与 conftest 产生 collection error。

## [0.1.5] - 2026-12-11

- 声明 `min_sdk_version = "2.7.1"`：ErisPulse 低于该版本时加载期报错并跳过本适配器。
- 接入组织复用 CI 门禁（ruff + 离线测试 + 构建），清理存量 lint；`protocol.__all__` 移除未定义的模块级导出 `upload_image_bytes`（该方法为 `OopzRest` 类方法，经类访问不受影响）。

## [0.1.4] - 2026/12/11

- 清除静默吞异常：WS 清理/重连、配置热更新、device_id 写回、附件 Content-Type 读取与 API 网络异常等路径分级记录日志（带账户上下文，不打印帧内容），坏帧跳过留痕；重连退避与文件下载超时集中为类常量 `RECONNECT_BASE_DELAY`/`RECONNECT_MAX_DELAY`/`FILE_DOWNLOAD_TIMEOUT`（行为不变）。

## [0.1.3] - 2026/12/09

- 新增全局配置开关 `strict_detail_type`（默认 `false`，含 zh_CN/en 双语描述）。开启后频道消息事件（`area` 非空的频道分支）`detail_type` 由 `group` 改为 `channel`；`group_id`、`channel_id`、`guild_id`、`oopz_area_id` 等字段取值不变，私聊不受影响。开关在适配器构造转换器时读取一次，修改后需重启生效。默认关闭保持旧行为，旧下游零影响。

## [0.1.2] - 2026/12/09

- 频道消息事件新增 `channel_id` 字段，与 `group_id` 同值（平台频道标识）。纯增量变更：`detail_type`、`group_id`、`guild_id` 等既有字段取值与语义不变，旧下游零影响。

## 0.1.1 (2026-12-09)

- 修复 `get_status`、`get_version`、`get_supported_actions` 对账户解析的依赖：未启动或无账户时也可本地查询，不触发登录或网络请求。响应对齐 OneBot12：状态返回启用账户的 `good/bots`（在线依据实际 WebSocket 连接），版本含 `impl/onebot_version`，支持动作返回去重排序的列表且包含三个元动作、不公布不支持的动作。

## 0.1.0 (2026-11-11)

首个版本。

- WebSocket 接入：账密二选一凭据（password / token），JWT 临期自动重登，断线指数退避重连
- 事件转换：频道/私聊消息（text/mention/mention_all/reply/image/audio/file 段）、撤回、编辑、表情回应、好友申请/删除、禁言、语音进出、频道增删改、域变更、身份组变更等 → OneBot12 标准事件
- 发送：Text/Image/@/回复/Important（公告样式）/Recall，图片经 COS 签名票上传；语音/视频/文件按标准 10002 降级
- 好友申请：复合 request_id（`<target>:<friendRequestId>`）无状态审批
- 标准动作：get_self_info / get_user_info / get_friend_list / get_group_info / get_group_list / get_guild_info / get_guild_list / get_channel_list / get_guild_members / delete_message / get_file / leave_guild
- 管理扩展（oopz.*）：频道增删、禁言/禁麦、踢人、域黑名单、成员列表、身份组分配、表情回应、消息置顶、历史消息、好友请求列表与审批
