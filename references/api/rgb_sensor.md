# 巡线传感器与自动巡线｜`icrobot.rgb_sensor`

设备端调用巡线功能时会自动启用传感器，关闭后再次使用也一样。不生成额外的启动或初始化调用。读取探头不等于让机器人运动，学习也不是每次使用前的必做步骤。

## 模式与探头

手动读取或学习时，根据用户的目标先调用 `icrobot.rgb_sensor.set_line_mode(mode)`。同一模式的连续检测只在循环前设置一次；切换检测内容时，在下一段读取前切换模式。只要求自动巡线时不手动设置模式。

| 检测内容 | `mode` | 单探头返回值 |
| --- | --- | --- |
| 二值、黑白线状态 | `1` | `0` 白，`1` 黑 |
| 灰度、明暗阈值 | `2` | 灰度值 `0–255` |
| 颜色识别 | `3` | `1` 红、`2` 橙、`3` 黄、`4` 绿、`5` 青、`6` 蓝、`7` 紫、`8` 黑、`9` 白 |

用 `icrobot.rgb_sensor.read_line_value(num)` 读取探头。按机器人从左到右的顺序选择整数参数；没指定探头时默认中间的 **M（2）**。

| 位置 | 最左 | 左内侧 | 中间 | 右内侧 | 最右 |
| --- | --- | --- | --- | --- | --- |
| 探头 | L1 | L2 | M | R2 | R1 |
| `num` | `0` | `1` | `2` | `3` | `4` |

“全部探头”“五路读数”用 `icrobot.rgb_sensor.read_line_value(5)`，一次返回按上述顺序排列的五项列表。`5` 不是第六个探头。判断黑白线用二值模式；识别颜色编号时用颜色模式，不混用两套黑白编码。

按用户的“大于、等于、小于”等条件生成 Python 比较，等于用 `==`。检查一次用 `if`；持续检测时把读取放进循环，每轮重新采样。只要求读取时不要自动学习或启动巡线。

“检查一次，灰度大于 128 就点亮红色尾灯”：

```python
icrobot.rgb_sensor.set_line_mode(2)
if icrobot.rgb_sensor.read_line_value(2) > 128:
    icrobot.taillight.rgb(255, 0, 0)
```

## 学习

用户要求学习、标定时才调用。学习由设备阻塞执行，返回后直接写下一步，不用循环重复学习或额外等待。

- 二值和灰度学习共用 `icrobot.rgb_sensor.start_grayscale_learning()`。二值学习先切到模式 `1`，灰度学习先切到模式 `2`。
- 颜色学习：切到颜色模式，调用 `icrobot.rgb_sensor.start_color_learning(num)`。`num` 是颜色编号，不是探头编号。只能学习 `1–7`（红到紫），不把黑、白作为学习参数。

“二值学习完成后，读取五个探头的黑白状态”：

```python
icrobot.rgb_sensor.set_line_mode(1)
icrobot.rgb_sensor.start_grayscale_learning()
states = icrobot.rgb_sensor.read_line_value(5)
```

“学习红色，再读取最右侧探头的颜色编号”：

```python
icrobot.rgb_sensor.set_line_mode(3)
icrobot.rgb_sensor.start_color_learning(1)
color = icrobot.rgb_sensor.read_line_value(4)
```

## 自动巡线与关闭

巡线速度是整数档位：`1` 低速（默认）、`2` 中速、`3` 高速。不使用底盘的速度范围或默认速度 `50`。“开始巡线”直接生成 `icrobot.rgb_sensor.line_tracking(1)`，两种自动巡线调用都不需要预先切换模式。

| 用户要求 | 设备端调用 | 行为 |
| --- | --- | --- |
| 开始自动巡线、沿线行驶 | `icrobot.rgb_sensor.line_tracking(speed)` | 启动一次，不在轮询中反复启动 |
| 自动巡线直到指定五路状态 | `icrobot.rgb_sensor.line_tracking_until(speed, line_data)` | 直接传停止条件，不额外调用 `line_tracking` |
| 停止自动巡线 | `icrobot.rgb_sensor.stop_line_tracking()` | 只停止自动巡线，保留传感器可用 |
| 关闭巡线传感器 | `icrobot.rgb_sensor.close()` | 关闭整个传感器，后续使用时自动启用 |

停止条件 `line_data` 是按 **L1、L2、M、R2、R1** 排列的五项列表，`0` 白、`1` 黑。将五位模式按原顺序逐位转换成整数，保留前导零，不取反，不把整串当作一个数。例：`01001` 对应 `[0, 1, 0, 0, 1]`，全白对应 `[0, 0, 0, 0, 0]`。探头、模式、颜色学习编号、速度档位或停止条件不合法时先询问，不补齐、截断或下载。

“巡线直到 11111”或“自动巡线直到五个探头都检测到黑色”：

```python
icrobot.rgb_sensor.line_tracking_until(1, [1, 1, 1, 1, 1])
```

“停止自动巡线，读取 L1 的二值状态，再关闭传感器”：

```python
icrobot.rgb_sensor.stop_line_tracking()
icrobot.rgb_sensor.set_line_mode(1)
left = icrobot.rgb_sensor.read_line_value(0)
icrobot.rgb_sensor.close()
```
