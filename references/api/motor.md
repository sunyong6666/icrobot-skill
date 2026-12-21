# 底盘与车轮｜`icrobot.motor`

先区分控制对象：“左转”是整车转向，“左轮转动”只控制左轮，“左轮 30、右轮 60”是同时给两轮设速。不要用单轮运动代替整车转向。

读取当前轮速、累计移动距离或清零里程时，查阅[传感器与条件判断](sensors.md)。读取数据不需要发出运动指令。

## 接口

| 动作 | 设备端调用 | 可指定的结束条件 |
| --- | --- | --- |
| 整车前进、往前走 | `icrobot.motor.move_forward(speed, duration=-1, distance=-1)` | 时间或直线距离 |
| 整车后退、倒车 | `icrobot.motor.move_backward(speed, duration=-1, distance=-1)` | 时间或直线距离 |
| 整车左转 | `icrobot.motor.turn_left(speed, duration=-1, distance=-1)` | 时间或转角 |
| 整车右转 | `icrobot.motor.turn_right(speed, duration=-1, distance=-1)` | 时间或转角 |
| 同时设置左右轮速度 | `icrobot.motor.drive(left_speed, right_speed)` | 只传两个速度，先左后右 |
| 单独控制左轮 | `icrobot.motor.leftmotor_drive(speed, duration=-1, distance=-1)` | 时间（秒）或距离（厘米） |
| 单独控制右轮 | `icrobot.motor.rightmotor_drive(speed, duration=-1, distance=-1)` | 时间（秒）或距离（厘米） |
| 底盘停止运动、刹车 | `icrobot.motor.move_stop()` | 无参数，只停止底盘，不结束程序 |

## 参数与执行顺序

- “速度”和“功率”都是速度参数，范围 `-100` 至 `100`，含两端。默认速度大小为 `50`，保留明确给出的 `0` 和负值。速度 `-1` 是有效值，不代表省略速度。
- **整车**用 `move_forward` 和 `move_backward` 区分前进和后退，不因后退自动把速度取负。**单轮**用速度正负控制方向：向前用正数，向后用负数。未指定速度时向前用 `50`、向后用 `-50`。指定“向后，速度 30”或“速度 -30”都传 `-30`，不重复取反。
- 对三参数接口，速度放第一位，后两个参数显式写出，未用的填 `-1`。时间 `duration` 用秒，如 `2s` 传 `2`。整车直行和单轮移动的 `distance` 都用厘米，向后移动也传正距离。只有整车左转、右转的 `distance` 表示角度，如左转 90 度传 `distance=90`。
- 三参数接口不指定结束条件时，后两个参数都填 `-1`，表示持续运动。不要擅自增加循环、延时或停车。若要求“前进完再转弯”却没给出前进的结束条件，先问要前进多久或多远。
- 指定时间、距离或转角时调用会阻塞到动作完成。后续动作按顺序直接写在下一行，不用 `time.sleep` 重复等待。只有用户另要求停顿时才额外等待。
- 速度越界、同一动作同时指定时间和距离或角度、前后移动指定角度、转向指定长度时，先澄清，不连接、不下载。单轮不支持按角度运动；遇到“右轮转 90 度”时，请用户改为指定秒数或厘米数，不自行换算或改成整车转向。

## 示例

“以 50 功率前进”：

```python
icrobot.motor.move_forward(50, duration=-1, distance=-1)
```

“前进 2 秒，左转 90 度，后退 10 厘米，再以速度 30 右转 1 秒，最后停车”：

```python
icrobot.motor.move_forward(50, duration=2, distance=-1)
icrobot.motor.turn_left(50, duration=-1, distance=90)
icrobot.motor.move_backward(50, duration=-1, distance=10)
icrobot.motor.turn_right(30, duration=1, distance=-1)
icrobot.motor.move_stop()
```

“左轮速度 -30，右轮速度 60”：

```python
icrobot.motor.drive(-30, 60)
```

“左轮向前移动 2 秒，再向后移动 2 厘米”：

```python
icrobot.motor.leftmotor_drive(50, duration=2, distance=-1)
icrobot.motor.leftmotor_drive(-50, duration=-1, distance=2)
```

“右轮以速度 30 向后移动 5 厘米，再以速度 20 持续向前转动”：

```python
icrobot.motor.rightmotor_drive(-30, duration=-1, distance=5)
icrobot.motor.rightmotor_drive(20, duration=-1, distance=-1)
```
