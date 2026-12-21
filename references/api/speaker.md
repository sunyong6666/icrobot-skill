# 扬声器（声音、音效、音乐）｜`icrobot.speaker`

## 接口与默认行为

| 调用 | 使用规则 |
| --- | --- |
| `icrobot.speaker.set_volume(vol)` | 设置音量，范围 `0–10`，默认 `7`。静音用 `0`，恢复默认用 `7`。 |
| `icrobot.speaker.play_music(filename)` | 默认非阻塞，开始播放后继续执行下一条语句。 |
| `icrobot.speaker.play_music_until_done(filename)` | 阻塞播放。要求“等播完”“播完再做下一步”时使用。 |
| `icrobot.speaker.stop_sounds()` | 停止播放，无参数。停止声音不等于设置音量为零。 |

指定音量时先设置再播放。未指定时沿用当前音量，不在每次播放前重设为 7。超出范围时先询问，不连接、不下载。两个播放接口都只传一个文件路径，不传端口或音量。阻塞播放不自动静音。

## 内置声音文件表

仅使用下表的 21 个文件。按中文含义、英文菜单名或文件名匹配，直接传最后一列的完整路径，保留大小写和下划线。不要重复拼接 `/flash/`。

| 中文名称或常见说法 | 英文菜单名 | 设备路径 |
| --- | --- | --- |
| 汽车、汽车声 | Car | `/flash/car.wav` |
| 猫叫、喵喵 | Cat | `/flash/cat.wav` |
| 狗叫、汪汪 | Dog | `/flash/dog.wav` |
| 警报、报警声 | Alarm | `/flash/alarm.wav` |
| 救护车 | Ambulance | `/flash/ambulance.wav` |
| 背景音乐、BGM | Background Music | `/flash/background.wav` |
| 自行车、单车 | Bicycle | `/flash/bicycle.wav` |
| 鸟叫、鸟鸣 | Bird | `/flash/bird.wav` |
| 公鸡叫、鸡鸣、打鸣 | Rooster | `/flash/cock.wav` |
| 牛叫、哞哞 | Cow | `/flash/cow.wav` |
| 失败、失败提示音 | Failure | `/flash/failure.wav` |
| 消防车、救火车 | Fire Truck | `/flash/fireEngine.wav` |
| 射击声、枪声、发射音效 | Shoot | `/flash/gunfire.wav` |
| 击打声、命中音效 | Hit | `/flash/hit.wav` |
| 马叫、马嘶 | Horse | `/flash/horse.wav` |
| 猪叫 | Pig | `/flash/pig.wav` |
| 警车、警笛 | Police | `/flash/police.wav` |
| 羊叫、咩咩 | Sheep | `/flash/sheep.wav` |
| 火车、列车 | Train | `/flash/train.wav` |
| 胜利、获胜音效 | Victory | `/flash/victory.wav` |
| 欢呼、喝彩 | Cheer | `/flash/wowu_.wav` |

没有完全匹配的声音时，根据声源或用途自动选表中最接近的一项，在反馈里说明替代关系。例如“播放麻雀叫声”用鸟鸣 `/flash/bird.wav`。不要猜测新文件名或使用外部音源。

## 示例

“播放猫叫”：

```python
icrobot.speaker.play_music('/flash/cat.wav')
```

“音量设为 5，等消防车声音播完再播放欢呼声”：

```python
icrobot.speaker.set_volume(5)
icrobot.speaker.play_music_until_done('/flash/fireEngine.wav')
icrobot.speaker.play_music('/flash/wowu_.wav')
```

“停止播放”：

```python
icrobot.speaker.stop_sounds()
```
