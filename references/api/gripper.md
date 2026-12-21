# 机械手（夹爪）｜`icrobot.gripper`

## 端口 `port`

端口指机械手在机器人上的安装位置。调用时传入整数，不省略参数。

| 位置描述 | 端口 |
| --- | --- |
| 上、上方、上面、顶部 | `1` |
| 前、前方、前面、前部 | `2`（默认） |

指定端口号时使用该端口；只说位置时按表转换。未指定端口和位置时默认用 `2`。若端口与位置冲突（如“前方的 1 号机械手”），或指定了不支持的端口，先询问，不套用默认值。

## 动作与执行方式

| 动作 | 非阻塞（默认） | 阻塞（等待动作完成） |
| --- | --- | --- |
| 松开、张开、打开 | `icrobot.gripper.open(port)` | `icrobot.gripper.open_until_done(port)` |
| 抓取、夹紧、闭合 | `icrobot.gripper.close(port)` | `icrobot.gripper.close_until_done(port)` |

非阻塞调用发出指令后继续执行下一条语句，不保证动作已经完成。只有明确要求阻塞、等待或“完成后再做下一步”时，才对需要等到完成的动作使用 `_until_done`。不要用固定延时猜测完成时间。

## 示例

“让机械手抓取”：

```python
icrobot.gripper.close(2)
```

“等上方机械手完全松开后，让前方机械手抓取”：

```python
icrobot.gripper.open_until_done(1)
icrobot.gripper.close(2)
```
