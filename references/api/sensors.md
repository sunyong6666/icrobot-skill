# 传感器与条件判断

以下接口在机器人程序运行时调用，不是 MCP 工具。判断和计算使用原始读数，点阵屏显示时先用 `str(...)` 转换。`get_device_status` 和下载回执都不包含这些读数。

巡线探头的模式切换、学习、检测和自动巡线见[巡线传感器](rgb_sensor.md)。

## 按钮、声音、电量与隐私开关

| 读数 | 设备端调用 | 返回值与判断 |
| --- | --- | --- |
| A 键、左键、左按钮 | `icrobot.leftkey.value()` | `0` 按下，`1` 松开 |
| B 键、右键、右按钮 | `icrobot.rightkey.value()` | `0` 按下，`1` 松开 |
| 环境声音大小 | `icrobot.asr.vol()` | 原始声音值，预计范围 `0–255`，上限待确认；未指定阈值时用 `> 60` |
| 电量 | `icrobot.power.value()` | 电量等级 `0–4`，不是百分比，不自行换算 |
| 隐私开关 | `icrobot.privacy_switch.value()` | `0` 开启隐私模式，`1` 关闭隐私模式 |

- 按键和隐私开关都用显式比较，不能把返回值直接当作“按下”或“开启”。例如两个按钮都按下用 `icrobot.leftkey.value() == 0 and icrobot.rightkey.value() == 0`。
- 区分环境声音与扬声器播放音量。只说“检测到声音”“听到声音时”用 `if icrobot.asr.vol() > 60:`。有明确阈值时按描述生成比较：“超过 80”用 `> 80`，“至少 80”用 `>= 80`。不把读数解释为分贝或具体声源。
- “检查一次”直接读取或用一次 `if`；“按下时”“检测到声音时”等需等待触发的需求，在循环内重新采样，轮询之间短暂等待。要求“每按一次”或“每次超过阈值只触发一次”时，记录上次状态，条件由假变真才触发，避免长按或持续响声反复执行。要求只触发一次时，完成动作后退出循环。

## 轮速与累计距离

| 用途 | 设备端调用 | 说明 |
| --- | --- | --- |
| 左轮当前速度 | `icrobot.motor.left_speed()` | 有符号读数 |
| 右轮当前速度 | `icrobot.motor.right_speed()` | 有符号读数 |
| 左轮累计移动距离 | `icrobot.motor.left_moving_distance()` | 厘米，可为负数 |
| 右轮累计移动距离 | `icrobot.motor.right_moving_distance()` | 厘米，可为负数 |
| 清零左右轮累计距离 | `icrobot.motor.clear_distance()` | 无参数，一次清除两轮的距离记录 |

程序运行后，两轮各自累计，车轮转动就会改变读数。保留正负号，读数不会在每条运动指令开始时自动归零。只在用户要求清零时调用 `clear_distance()`，不要在轮询中反复清零。测某一段的有符号位移时，用同一车轮的结束读数减去开始读数；这不等于来回运动的总路程。

组合运动和检测时注意：[底盘](motor.md)的定时、定距和定角动作会阻塞，同一循环在动作结束前不能继续读取传感器。

## 示例

“检查一次，如果按下 B 键，就在点阵屏显示电量等级”：

```python
if icrobot.rightkey.value() == 0:
    icrobot.display.show_text(str(icrobot.power.value()))
```

“每按一次 A 键清零一次里程”：

```python
was_pressed = False
while True:
    pressed = icrobot.leftkey.value() == 0
    if pressed and not was_pressed:
        icrobot.motor.clear_distance()
    was_pressed = pressed
    time.sleep(0.05)
```

“持续检测，隐私模式关闭且检测到声音时尾灯亮蓝色，否则熄灭”：

```python
while True:
    if icrobot.privacy_switch.value() == 1 and icrobot.asr.vol() > 60:
        icrobot.taillight.rgb(0, 0, 255)
    else:
        icrobot.taillight.rgb(0, 0, 0)
    time.sleep(0.05)
```
