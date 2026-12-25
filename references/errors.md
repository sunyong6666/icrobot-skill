# 串口与蓝牙 MCP 故障处理

按主技能的“简短反馈与选择按钮”回复：只说已知原因和一个可执行的下一步，有选择时优先提供按钮。以下字段与排查项只用于内部判断，除非用户要求排障详情，不逐项展示。读取 `error.code/message/retryable`、`stage` 和 `cleanup_complete`。`retryable=true` 不等于允许自动重试。MCP 工具缺失不等于没找到设备，可提示“机器人连接服务不可用，请先在 WorkBuddy 中启用该服务。”

## 选路与连接

- `NO_DEVICES`：两种方式都未发现设备，询问选 USB 串口还是蓝牙，待用户选择。手动指定方式时，无候选只解释该方式的情况。
- `MULTIPLE_DEVICES`：按 `candidates` 生成可区分的设备选项，内部保留方式和完整 ID，等待选择。不要换通道。
- `SCAN_REQUIRED`：对已选目标按原通道补扫一次，仅当原设备确实还在时继续连接；再次失败就停止。`UNKNOWN_DEVICE`：查连接列表，本进程无记录不代表设备离线。
- `SCAN_FAILED`、`SCAN_TIMEOUT`、`DEVICE_NOT_FOUND`、`CONNECT_FAILED`、`CONNECT_TIMEOUT`、`PERMISSION_DENIED`：内部核对失败阶段和连接方式，只给一个针对性的建议，不罗列排查项。例如“没有蓝牙访问权限，请允许应用使用蓝牙。”
- `SERIAL_UNAVAILABLE`：检查串口依赖、驱动和设备；`SERIAL_PORT_BUSY`：请用户检查占用该端口的程序；`BLUETOOTH_UNAVAILABLE`：检查蓝牙开关、权限和适配器。
- 串口就绪由 MCP 判断：模式确认或连续有效的 37 项整数上报均可允许尝试上传。只有独立的上传成功回执才能确认下载。BLE 仍需订阅 FFF2 并写入 FFF4。串口的 `SERIAL_REJECTED` 表示设备未接受相应命令，不套用 BLE 状态码。
- 串口连接时 `stage=download_mode` 且超时（`CONNECT_TIMEOUT`）或被拒绝（`DOWNLOAD_MODE_FAILED`）：尚未上传程序。超时请检查 USB 连接，明确拒绝则说明设备拒绝切换模式。不能由超时推断程序正在运行；用户明确说在运行时才请其先手动停止。核对 `cleanup_complete` 和设备快照；已释放的端口不能调用恢复工具，用户要求重试时按原串口重新连接，不换蓝牙。
- `CONNECTION_LIMIT`、`TARGET_MISMATCH`：当前连接与目标冲突或已变化，核对原 ID，不能改写另一台。`CONNECTION_VERIFYING` 或 `state=verifying`：连接待核实，至少半秒后复查原 ID 一次，不猜测已断线。`DISCONNECT_FAILED`：清理未确认，停止切换。`CONNECTION_LOST`：核对原连接记录和断线原因。
- `BUSY`：当前下载未开始，等待在途操作结束。`INVALID_ARGUMENT`：按提示纠正。`SERVER_CLOSED`：提示重新接入服务，之前记录不再有效。

## 下载失败与恢复

- `NOT_CONNECTED` 只表示当前实例没有活动连接。`DOWNLOAD_WRITE_FAILED` 表示写入失败，`INVALID_STATUS` 表示回执格式异常，`DOWNLOAD_CANCELLED` 表示请求被取消。拒绝写入时可能没有阶段、进度或 `device_status`。没有有效回执时为 `null`，不要补成 0。
- 串口准备下载通道失败（`stage=download_mode`）时，本次脚本未发送。串口 `stage=upload` 仅统计整份脚本的确认；`INVALID_STATUS`、`bytes_sent=0` 或 `device_status=null` 不能证明程序没有写入。BLE 阶段为 `start/data/end`（开始/数据/结束）；状态 1、2 分别表示设备报告失败和设备端超时，对应 `DEVICE_DOWNLOAD_FAILED`、`DEVICE_DOWNLOAD_TIMEOUT`。数据全部发出也要等待结束确认。
- `DOWNLOAD_TIMEOUT` 为本机超时。未收到确认不代表设备没写入，尤其是结束包超时。不要自行续传、重发或切换通道。
- `DOWNLOAD_INTERRUPTED` 表示下载时蓝牙状态异常，本次结果未确认。即使之后查到蓝牙在线，也要先按下方流程恢复下载通道。
- 串口 `stage=upload` 且 `INVALID_STATUS`：核对连接后请用户先检查目标坑位，不推断程序正在运行，不建议直接重发。用户已确认写入则无需再次下载。仅用户排障时可提供 `serial_reply_diagnostic` 的脱敏格式；不要把它当作设备确认。

### 失败当轮：只核实并提问

查原 ID 的 `get_device_status`，核对同一 `instance_id`、目标和方式；没有记录再查 `list_connections`。不重扫、不发送停止指令、不恢复或重发。已发起下载但无法确认原连接时，提示结果未知，只提供“仅重连并查状态 / 暂不操作”。仍在下载或核实连接时先等待，不重复操作。

- **蓝牙仍在线且下载超时**（`DOWNLOAD_TIMEOUT`、`DEVICE_DOWNLOAD_TIMEOUT` 或工具调用超时且未确认结果）：先问“机器人还在运行程序吗？如果在运行，请先手动停止再重试。”不能从循环代码、上次下载成功或本次超时推断运行状态。已明确在运行就直接提示手动停止。
  - `start`：本次程序正文尚未发送，提供“已停止，重新下载 / 没有运行，重新下载 / 暂不操作”。
  - `data/end` 或阶段未知：提示写入结果未确认，请先核对目标坑位。提供“已停且未写入，重新下载 / 已写入，无需重试 / 暂不操作”。
  - **提问后立即停下**。即使有恢复或重连标记，也不尝试恢复、不询问重连。用户只说“已停止”就只问是否重试；只说“再试一次”且未确认运行状态，就先补问是否已停止。每次新超时都要重新确认。
- 串口上传超时且仍连接：按主技能的“串口上传超时”提示先核对坑位，不把上报当作成功或运行状态。串口回执格式异常按上方规则处理。

### 用户回复后：按所选动作继续

1. 仅在失败后收到新的恢复或下载请求时，查 `list_connections` 核对同一实例、唯一在线的原目标及方式。蓝牙超时后还须确认已停止或未运行。已经就绪且要求重试时，用原程序、原坑位和原设备 ID 下载一次；只查状态或取消时不写入。
2. 原串口仍为 `state=connected` 且 `serial_retry_ready=true` 或 `serial_reopen_ready=true` 时，用户再次要求下载或提出新编程任务，按主技能直接提交一次，不另调恢复工具。后者由服务重开原串口一次；用户禁止重连、重开失败或目标变化就停止。不要求拔插线缆。
3. 只要求恢复，或蓝牙及旧版服务需先恢复再下载：原连接仍为 `state=connected`、`recovery_required=true` 时，调用 `recover_download`，传原设备完整 ID、`allow_reconnect=false`。蓝牙超时后，只有满足第 1 步的确认条件才传 `program_stopped_confirmed=true`（旧服务未提供此参数时仍须等用户确认）。若返回 `STOP_CONFIRMATION_REQUIRED`，先询问并等待用户回复，不自行补传确认。恢复成功后再查原目标、方式及 `download_ready=true`。只要求恢复时到此为止；已明确要求下载才发送一次。
4. **仅当第 3 步返回 `DISCONNECT_REQUIRED` 且原连接仍在**，才询问是否允许断开并重连原设备。下载返回的 `reconnect_required=true` 不能跳过前面步骤。获得单独授权后复核原目标，按第 3 步传 `allow_reconnect=true` 允许原方式重连一次。失败或目标不明就停止，不换设备或通道。
