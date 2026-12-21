# 外接执行器｜伺服电机、舵机、激光、风扇

## 先核对接线

| 执行器 | 端口选择 | 程序开头的初始化 |
| --- | --- | --- |
| 外接伺服电机 | `1` 上方，`2` 前方，`3` 和 `4` 均在后方；无默认端口 | `m1 = icrobot.servo_motor(port, addr)` |
| 舵机 | 仅 1 号 | `icrobot.servo.set_port()` |
| 激光 | 仅 1 号 | `icrobot.laser.set_port()` |
| 风扇 | 仅 1 号 | `icrobot.fan.set_port()` |

- 伺服电机可按明确的端口号或唯一位置选口。没说接在哪就问“伺服电机接在几号端口（1–4）？”；只说“后面”就问“后面是 3 号还是 4 号？”。地址、灯色和变量名不能代替端口。
- 舵机、激光、风扇未提端口或指定 1 号（上方）时直接生成，`set_port()` 不传参数。指定其他端口或位置时先提示并等用户确认改接，例如“风扇只能接在 1 号端口（机器人上方），不能接 2 号。可以改接到 1 号吗？”
- 端口越界、位置与编号矛盾、多个模块争用同一插口（如舵机和风扇）或参数越界时，先澄清，不擅自换口、截断数值、连接或下载。
- 各示例是独立程序。组合时把全部对象创建和 `set_port()` 集中在动作之前，循环或条件中复用。不要把外接电机写成[底盘车轮](motor.md)的 `icrobot.motor`，也不要把伺服电机写成舵机。

## 伺服电机

每台电机按端口和地址创建一次，用独立变量保存。地址传十六进制整数，不是字符串。未指定地址或灯色用通用地址。

| 通用（默认） | 红灯 | 绿灯 | 蓝灯 | 黄灯 |
| --- | --- | --- | --- | --- |
| `0x50` | `0x51` | `0x52` | `0x53` | `0x54` |

速度 `velocity` 范围 `-100` 到 `100`，省略时为 `50`，保留指定的负值和零。停止用 `run(0)`，不是底盘停车。

| 用户意图 | 对已创建对象的调用 |
| --- | --- |
| 按速度运行 | `m1.run(velocity)` |
| 停止 | `m1.run(0)` |
| 按速度运行指定时长 | `m1.run_for_time(velocity, duration)` |
| 转到指定的绝对位置 | `m1.run_to_absolute_position(velocity, position)` |
| 从当前位置再转动指定的相对量 | `m1.run_to_relative_position(velocity, position)` |
| 读取当前绝对位置 | `position = m1.get_absolute_position()` |

- `duration` 用秒，`position` 用度。伺服电机的位置角度暂无已知范围，不套用舵机的 `0–180` 度限制，也不自行对 360 取模。“转到 90 度”用绝对位置，“再转 90 度”用相对位置。
- `run_for_time`、`run_to_absolute_position`、`run_to_relative_position` 都阻塞到动作完成。下一步直接写在下一行，不另加等时延迟；期间同一循环不能继续轮询按键。

“上方伺服电机运行 2 秒，转到 90 度，再转 45 度”：

```python
m1 = icrobot.servo_motor(1, 0x50)
m1.run_for_time(50, 2)
m1.run_to_absolute_position(50, 90)
m1.run_to_relative_position(50, 45)
```

“按住 A 键时让前方红灯伺服电机运行，松开就停”：

```python
m1 = icrobot.servo_motor(2, 0x51)
while True:
    if icrobot.leftkey.value() == 0:
        m1.run(50)
    else:
        m1.run(0)
    time.sleep(0.05)
```

“读取 3 号伺服电机的绝对位置，让 4 号蓝灯伺服电机以速度 30 转到该位置”：

```python
m1 = icrobot.servo_motor(3, 0x50)
m2 = icrobot.servo_motor(4, 0x53)
position = m1.get_absolute_position()
m2.run_to_absolute_position(30, position)
```

## 舵机、激光和风扇

| 执行器 | 动作 | 参数 |
| --- | --- | --- |
| 舵机 | `icrobot.servo.write_angle(du)` | 目标角度 `0–180` 度 |
| 激光 | `icrobot.laser.on(lum)`、`icrobot.laser.off()` | 亮度 `0–100`，关闭时无参数 |
| 风扇 | `icrobot.fan.on(lum)`、`icrobot.fan.off()` | 有符号速度 `-100` 到 `100`，正转用正值，反转用负值；关闭时无参数 |

仅关闭时也先初始化。只说“打开激光”默认亮度 `50`，只说“打开风扇”默认速度 `50`，只说“风扇反转”用 `-50`。显式给出的 `0` 不替换为默认值。舵机未指定目标角度时先询问。

“舵机转到 90 度”：

```python
icrobot.servo.set_port()
icrobot.servo.write_angle(90)
```

“激光亮度 20，打开 1 秒后关闭”：

```python
icrobot.laser.set_port()
icrobot.laser.on(20)
time.sleep(1)
icrobot.laser.off()
```

“风扇以 60 的速度反转 2 秒后关闭，间隔 1 秒，重复 3 次”：

```python
icrobot.fan.set_port()
for _ in range(3):
    icrobot.fan.on(-60)
    time.sleep(2)
    icrobot.fan.off()
    time.sleep(1)
```
