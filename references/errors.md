# 蓝牙 MCP 故障处理

按技能入口的语言规则，默认用简体中文说明设备、结果、已知原因和下一步。遇到英文报错时，解释含义并保留原始错误码，例如“连接超时（`CONNECT_TIMEOUT`），请检查机器人是否开机并靠近电脑。”

`ok=false` 时读取 `error.code/message/retryable` 及可用的 `stage`。`retryable=true` 不是重试授权。不要循环调用、擅自更换目标或隐瞒失败。

- `SCAN_REQUIRED`：为已选目标补扫一次，仅当原 ID 仍在时继续原连接请求；再次失败就停止。`UNKNOWN_DEVICE`：查连接列表，说明本次服务无此记录。`DEVICE_NOT_FOUND`：提示核对供电、距离和广播后重新扫描。
- `CONNECTION_LIMIT`：查谁占用连接，再按切换流程处理。`DISCONNECT_FAILED`、`DISCONNECT_REQUIRED`、`CONNECTION_LOST`：查原设备当前状态，按需先断开再连接；仅在已获授权时执行恢复操作。
- `PERMISSION_DENIED`、`BLUETOOTH_UNAVAILABLE`：检查本机蓝牙权限、开关和适配器。`SCAN_TIMEOUT`、`SCAN_FAILED`、`CONNECT_TIMEOUT`、`CONNECT_FAILED`：说明扫描或连接失败，建议检查距离、广播和其他连接。`stage=download_mode` 或 `DOWNLOAD_MODE_FAILED` 表示订阅或模式写入阶段失败，核对 FFF2 通知和 FFF4 写入支持，检查清理结果。
- `BUSY`：当前操作未开始，等在途操作结束。`INVALID_ARGUMENT`：按工具参数提示纠正。`SERVER_CLOSED`：提示重新接入服务，之前的记录不再有效。没有蓝牙工具时提示检查 WorkBuddy 中的本地 MCP 配置，不能把工具不可用说成没扫描到设备。

## 下载失败补充

- `NOT_CONNECTED`：未连接，不能下载；核对目标。`DOWNLOAD_WRITE_FAILED` 表示写入失败，`INVALID_STATUS` 表示 FFF2 回执格式异常，都不能据此推断完整程序已写入。
- `DEVICE_DOWNLOAD_FAILED`、`DEVICE_DOWNLOAD_TIMEOUT` 是设备回传的失败和超时；`DOWNLOAD_TIMEOUT` 是本机写入或等待回执超时。未进入下载流程就被拒绝时，可能没有 `stage`、进度和 `device_status`，不要补造为 0。
- 若 `reconnect_required=true`，先查询原 ID。仍在线时需要先断开；掉线则无需重复断开。只有用户要求恢复时才重连原目标；再次下载需要明确的写入请求，不能把重连视为重发许可。
