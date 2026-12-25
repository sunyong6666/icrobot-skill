# 外接传感器｜摇杆、超声波、电位器、霍尔、人体红外

## 接线与初始化

| 传感器 | 端口 | 程序开头初始化一次 | 读取方式 |
| --- | --- | --- | --- |
| 摇杆（操纵杆） | 1–4，无默认值 | `m = icrobot.joystick_sensor(port)` | 通过对象 `m` 读取轴值或判断方向 |
| 超声波 | 仅 1 号 | `icrobot.ultrasonic.set_port()` | `icrobot.ultrasonic.get()`，距离，单位厘米（cm） |
| 电位器（旋钮） | 仅 1 号 | `icrobot.potentiometer.set_port()` | `icrobot.potentiometer.value()`，数值 `0–1024`（含两端） |
| 霍尔传感器 | 仅 1 号 | `icrobot.hall.set_port()` | `icrobot.hall.value()`，`1` 检测到磁铁，`0` 未检测到 |
| 人体红外（PIR） | 仅 1 号 | `icrobot.pir.set_port()` | `icrobot.pir.value()`，`1` 检测到人，`0` 未检测到 |

- 摇杆端口传整数。上方是 1 号，前方是 2 号，后方有 3、4 两个端口。未说明接线时问“摇杆接在哪个端口（1–4）？”；只说后方时问“是 3 号还是 4 号？”。“向上推摇杆”是方向，不是安装位置。
- 其余四种传感器未指定端口或明确接在 1 号时直接生成，`set_port()` 不传参数，也不把其返回值当作对象。指定其他端口或位置时先提示，例如“超声波传感器只能接 1 号口（上方），不能接 2 号口。能改接到 1 号口吗？”不能静默改口。
- 端口不明、越界、位置与编号矛盾或端口冲突时，先澄清，不连接、不下载。检查同一程序中所有模块，例如 1 号摇杆与超声波冲突，人体红外与[风扇](actuators.md)也都需要 1 号口。不能靠先后调用 `set_port()` 解决接线冲突。
- 各示例为独立程序。只初始化实际使用的模块；持续检测时，在循环内重新读取，循环外创建对象或设置端口。读数供设备端判断或显示，不是 MCP 可直接查询的实时数据。

## 摇杆读数

| 需求 | 调用 | 返回值 |
| --- | --- | --- |
| X 轴、Y 轴输出 | `m.get_x()`、`m.get_y()` | 各为 `-100` 到 `100` 的数值，保留负数和零 |
| 上、下、左、右 | `m.is_up()`、`m.is_down()`、`m.is_left()`、`m.is_right()` | 布尔值，`True` 表示对应方向成立 |

方向判断直接用 `if m.is_up():` 等，不套用按键的 `== 0` 或摄像头的反向判断。按轴值比较时使用用户给出的阈值，不猜测方向与轴值正负的对应关系。

“读取 3 号摇杆的两个轴值”：

```python
m = icrobot.joystick_sensor(3)
x = m.get_x()
y = m.get_y()
```

“前方摇杆向上推时尾灯亮绿，其他时候熄灭”：

```python
m = icrobot.joystick_sensor(2)
while True:
    if m.is_up():
        icrobot.taillight.rgb(0, 255, 0)
    else:
        icrobot.taillight.rgb(0, 0, 0)
    time.sleep(0.05)
```

## 1 号口传感器

- 超声波按厘米比较距离，例如“小于 0.2 米”用 `distance < 20`。未确认无回波时的特殊返回值，不擅自将某个读数解释为无目标。
- 电位器按原值比较；明确要求百分比时用 `value * 100 / 1024`。不要把上限写成 1023。
- 霍尔和人体红外用 `== 1` 判断检测到，用 `== 0` 判断未检测到。要求每次出现只触发一次时，记录上次读数，仅在从 0 变为 1 时触发。

“每隔 0.2 秒在点阵屏上显示超声波距离”：

```python
icrobot.ultrasonic.set_port()
while True:
    distance = icrobot.ultrasonic.get()
    icrobot.display.show_text(str(distance))
    time.sleep(0.2)
```

“把电位器读数按百分比显示在点阵屏上”：

```python
icrobot.potentiometer.set_port()
value = icrobot.potentiometer.value()
icrobot.display.show_text(str(value * 100 / 1024))
```

“检查一次，检测到磁铁时尾灯亮蓝，否则熄灭”：

```python
icrobot.hall.set_port()
if icrobot.hall.value() == 1:
    icrobot.taillight.rgb(0, 0, 255)
else:
    icrobot.taillight.rgb(0, 0, 0)
```

“持续用人体红外检测，有人时尾灯亮红，否则熄灭”：

```python
icrobot.pir.set_port()
while True:
    if icrobot.pir.value() == 1:
        icrobot.taillight.rgb(255, 0, 0)
    else:
        icrobot.taillight.rgb(0, 0, 0)
    time.sleep(0.05)
```
