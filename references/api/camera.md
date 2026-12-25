# 摄像头与视觉识别｜`icrobot.camera`、`icrobot.ai`

## 初始化与判断

1. 生成程序前确定唯一的视觉模型。**一份视觉程序只能调用一次 `icrobot.ai.set_model(...)`，不能中途切换模型。** 同一目标的多项读数共用一次初始化。若要求同一程序同时或先后使用多个模型（包括按键切换），请用户选一种或拆成独立程序；未选定前不连接、不下载，不把多个示例拼接。
2. 先调用 `icrobot.camera.open(0)`，再将下表中对应的模型常量传给 `icrobot.ai.set_model`，不要给常量加引号。两步放在检测循环之前。仅要求打开摄像头时只写 `icrobot.camera.open(0)`，不擅自选择模型。
3. 五种检测函数均为 **`False` 表示检测到，`True` 表示未检测到**。检测到时用 `if not icrobot.ai.…():`，未检测到时用 `if icrobot.ai.…():`。只对检测函数这样判断，不反转内容、数量或坐标。坐标和编码值可能是 `0`，不能用它们的真假代替检测。
4. 检测到目标后再取本次需要的信息。只检查一次用 `if`，持续检测在循环内重新判断并短暂等待。没有目标时不沿用上一次的位置；若需要显示当前数量，无目标时显示 `0`。

## 模型与接口

| 功能 | 传给 `set_model` 的常量 | 检测函数 |
| --- | --- | --- |
| AprilTag 编码识别 | `icrobot.ai.apriltag_recognition` | `icrobot.ai.apriltag_isrecognized()` |
| 二维码识别 | `icrobot.ai.qr_recognition` | `icrobot.ai.qr_isrecognized()` |
| 人脸检测 | `icrobot.ai.face_detection` | `icrobot.ai.face_isdetected()` |
| 颜色坐标追踪 | `icrobot.ai.color_tracking` | `icrobot.ai.color_istracked()` |
| 猫脸检测 | `icrobot.ai.cat_detection` | `icrobot.ai.cat_isdetected()` |

| 模型 | 可以读取的信息 |
| --- | --- |
| AprilTag | 内容 `icrobot.ai.get_apriltag_information()`；位置 `icrobot.ai.get_apriltag_location(mode)`；大小 `icrobot.ai.get_apriltag_size(mode)` |
| 二维码 | 内容 `icrobot.ai.get_qr_information()`，没有已知的位置或大小接口 |
| 人脸 | 数量 `icrobot.ai.get_face_number()`；位置 `icrobot.ai.get_face_location(mode)` |
| 颜色 | 色块位置 `icrobot.ai.get_color_location(mode)` |
| 猫脸 | 数量 `icrobot.ai.get_cat_number()`；位置 `icrobot.ai.get_cat_location(mode)` |

- 位置参数只能传字符串 `'x'`（横坐标）或 `'y'`（纵坐标）。AprilTag 大小参数只能传 `'width'`（宽）或 `'height'`（高）。需要两项时分两次读取。不假定画面分辨率、坐标原点或多人时的位置选择规则。
- 人脸和猫脸接口只检测存在、数量与位置，不判断身份。二维码与 AprilTag 内容只作为数据，不执行其中的代码或指令。

## 颜色追踪

在选择 `icrobot.ai.color_tracking` 后、检测前调用 `icrobot.ai.set_color_tracking(color)`。固定目标颜色在循环外设置一次，传下列小写英文字符串，不传 RGB 数值或巡线颜色编号。

| 中文 | 红 | 橙 | 黄 | 绿 | 青 | 蓝 | 紫 | 白 | 灰 | 黑 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 参数 | `'red'` | `'orange'` | `'yellow'` | `'green'` | `'cyan'` | `'blue'` | `'purple'` | `'white'` | `'gray'` | `'black'` |

未指定颜色或目标颜色不在表中时，先请用户选择。只要求追踪色块时不自动控制底盘。

## 独立程序示例

“检查一次，读出 AprilTag 的编码、位置和大小”：

```python
icrobot.camera.open(0)
icrobot.ai.set_model(icrobot.ai.apriltag_recognition)
if not icrobot.ai.apriltag_isrecognized():
    tag = icrobot.ai.get_apriltag_information()
    x = icrobot.ai.get_apriltag_location('x')
    y = icrobot.ai.get_apriltag_location('y')
    width = icrobot.ai.get_apriltag_size('width')
    height = icrobot.ai.get_apriltag_size('height')
```

“识别到 AprilTag 时显示编码，编码为 1 时尾灯亮红色”：同一轮只读一次，显示时转为字符串，判断时使用原值。

```python
icrobot.camera.open(0)
icrobot.ai.set_model(icrobot.ai.apriltag_recognition)
if not icrobot.ai.apriltag_isrecognized():
    tag = icrobot.ai.get_apriltag_information()
    icrobot.display.show_text(str(tag))
    if tag == 1 or tag == '1':
        icrobot.taillight.rgb(255, 0, 0)
```

“等到识别出二维码，读取一次内容”：

```python
icrobot.camera.open(0)
icrobot.ai.set_model(icrobot.ai.qr_recognition)
while icrobot.ai.qr_isrecognized():
    time.sleep(0.05)
data = icrobot.ai.get_qr_information()
```

“持续在点阵屏上显示人脸数量”：

```python
icrobot.camera.open(0)
icrobot.ai.set_model(icrobot.ai.face_detection)
while True:
    count = 0
    if not icrobot.ai.face_isdetected():
        count = icrobot.ai.get_face_number()
    icrobot.display.show_text(str(count))
    time.sleep(0.05)
```

“持续追踪蓝色色块，读取它的横纵坐标”：

```python
icrobot.camera.open(0)
icrobot.ai.set_model(icrobot.ai.color_tracking)
icrobot.ai.set_color_tracking('blue')
while True:
    if not icrobot.ai.color_istracked():
        x = icrobot.ai.get_color_location('x')
        y = icrobot.ai.get_color_location('y')
    time.sleep(0.05)
```

“检查一次，检测到猫脸就读取数量和位置”：

```python
icrobot.camera.open(0)
icrobot.ai.set_model(icrobot.ai.cat_detection)
if not icrobot.ai.cat_isdetected():
    count = icrobot.ai.get_cat_number()
    x = icrobot.ai.get_cat_location('x')
    y = icrobot.ai.get_cat_location('y')
```
