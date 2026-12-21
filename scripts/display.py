"""为 24×8 点阵屏排版、预览并输出一行设备端代码，不连接机器人。"""

import argparse
import sys


WIDTH, HEIGHT = 24, 8

# 只画主体，不在图稿中手填屏幕边距。每一行对应实际的一行 LED。
ICONS = {
    "heart": [
        ".##..##.",
        "########",
        "########",
        ".######.",
        "..####..",
        "...##...",
    ],
    "smile": [
        ".##....##.",
        ".##....##.",
        "..........",
        "#........#",
        ".#......#.",
        "..######..",
    ],
    "wink": [
        ".##.......",
        ".##...###.",
        "..........",
        "#........#",
        ".#......#.",
        "..######..",
    ],
    "sad": [
        ".##....##.",
        ".##....##.",
        "..........",
        "..######..",
        ".#......#.",
        "#........#",
    ],
    "cat": [
        "#........#",
        "##......##",
        "#.######.#",
        "#........#",
        "#.#....#.#",
        "#...##...#",
        "#........#",
        ".########.",
    ],
    "fish": [
        "...####......#",
        ".########..###",
        "##.###########",
        "##############",
        ".########..###",
        "...####......#",
    ],
    "car": [
        "....#####.....",
        "...#..#..#....",
        "..#...#...#...",
        ".############.",
        "##############",
        "..##......##..",
    ],
    "right": [
        "........##..",
        ".........##.",
        "############",
        "############",
        ".........##.",
        "........##..",
    ],
}
ICONS["left"] = [row[::-1] for row in ICONS["right"]]


def center_icon(rows: list[str]) -> list[str]:
    """只排版小图稿，保持原比例和内部间距，不拉伸、不裁剪。"""
    if not rows or not rows[0]:
        raise ValueError("小图不能为空。")
    width, height = len(rows[0]), len(rows)
    if width > WIDTH or height > HEIGHT or any(len(row) != width for row in rows):
        raise ValueError("小图各行必须等宽，最多 24 列、8 行。")
    if any(set(row) - {".", "#", "0", "1"} for row in rows):
        raise ValueError("小图仅支持 . 或 0（灭）、# 或 1（亮）。")

    left, top = (WIDTH - width) // 2, (HEIGHT - height) // 2
    canvas = ["0" * WIDTH] * HEIGHT
    for y, row in enumerate(rows, top):
        bits = row.replace(".", "0").replace("#", "1")
        canvas[y] = ("0" * left + bits).ljust(WIDTH, "0")
    return canvas


def pack_image(rows: list[str]) -> list[int]:
    """接受一个 192 位行优先字符串，或自上而下的八行像素。"""
    if len(rows) == 1 and len(rows[0]) == WIDTH * HEIGHT:
        bits = rows[0]
        rows = [bits[i:i + WIDTH] for i in range(0, len(bits), WIDTH)]
    if len(rows) != HEIGHT or any(len(row) != WIDTH for row in rows):
        raise ValueError("图像必须是 192 位，或 8 行、每行 24 位。")
    if any(set(row) - {"0", "1"} for row in rows):
        raise ValueError("像素只能是 0（灭）或 1（亮）。")

    # 每列一个字节，顶行是 bit 0，底行是 bit 7。
    return [sum(int(row[x]) << y for y, row in enumerate(rows)) for x in range(WIDTH)]


def preview(columns: list[int]) -> str:
    """从最终列字节还原，按两个等宽字符一个像素近似正方形。"""
    return "\n".join(
        "".join("##" if column & (1 << y) else ". " for column in columns)
        for y in range(HEIGHT)
    )


def display_text(text: str) -> str:
    """只保留固件字库中有宽度的字符（包括空格），其余逐字符替换。"""

    def supported(code: int) -> bool:
        return (
            32 <= code <= 35
            or code == 37
            or 39 <= code <= 63
            or 65 <= code <= 91
            or 97 <= code <= 125
        )

    return "".join(ch if supported(ord(ch)) else "?" for ch in text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    image = commands.add_parser("image", help="将 0/1 点阵转换为 show_image 调用")
    image.add_argument("rows", nargs="+", help="192 位字符串或 8 个 24 位字符串")
    icon = commands.add_parser("icon", help="居中排版小图或使用内置图案")
    icon.add_argument("rows", nargs="+", help="等宽的小图行串（.# 或 01），或 " + "、".join(ICONS))
    for command in (image, icon):
        command.add_argument("--mode", type=int, choices=range(5), default=0, help="显示方式，默认静态")
        command.add_argument("--preview", action="store_true", help="将最终像素预览写到标准错误")
    text = commands.add_parser("text", help="将字符串转换为 show_text 调用")
    text.add_argument("value", help="需要在设备上显示的原始文字")
    args = parser.parse_args()

    if args.command == "text":
        print(f"icrobot.display.show_text({display_text(args.value)!r})")
        return
    try:
        rows = args.rows
        if args.command == "icon":
            if len(rows) == 1 and rows[0] in ICONS:
                rows = ICONS[rows[0]]
            rows = center_icon(rows)
        columns = pack_image(rows)
    except ValueError as error:
        parser.error(str(error))
    if args.preview:
        print(preview(columns), file=sys.stderr)
    values = ", ".join(f"0x{column:02X}" for column in columns)
    print(f"icrobot.display.show_image([{values}], {args.mode})")


if __name__ == "__main__":
    main()
