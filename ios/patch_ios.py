#!/usr/bin/env python3
"""把上游《吞食天地》Godot 工程改造成可导出 iOS 的版本。

只做三件事：
1. 触屏逻辑原来只认 android 特征标签，补上 ios，让虚拟按键在 iPhone 上可用。
2. project.godot 只给 Android 覆盖了横屏方向，iOS 读的是不带后缀的那一项，补上。
3. 在 export_presets.cfg 末尾追加 iOS 导出预设（只生成 Xcode 工程，签名交给 SideStore）。

每处替换都做存在性校验，上游代码变动时会直接报错，不会静默产出一个没有虚拟按键的包。
"""

import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "game")
if not (root / "project.godot").is_file():
    raise SystemExit(f"[FAIL] {root} 里没有 project.godot，路径不对")


def patch(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = root / rel
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"[FAIL] {rel} 里找不到要替换的内容：{old!r}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"[ok] {rel}")


patch(
    "game/rendering/game_display.gd",
    [(
        'static var touch_enabled := OS.has_feature("android") or "--touch-controls" in OS.get_cmdline_user_args()',
        'static var touch_enabled := OS.has_feature("android") or OS.has_feature("ios") '
        'or "--touch-controls" in OS.get_cmdline_user_args()',
    )],
)

patch(
    "game/ui/touch_controls.gd",
    [
        (
            'if OS.has_feature("android"):',
            'if OS.has_feature("android") or OS.has_feature("ios"):',
        ),
        (
            'elif not OS.has_feature("android") and event.device != InputEvent.DEVICE_ID_EMULATION:',
            'elif not (OS.has_feature("android") or OS.has_feature("ios")) '
            'and event.device != InputEvent.DEVICE_ID_EMULATION:',
        ),
    ],
)

patch(
    "project.godot",
    [(
        "window/handheld/orientation.android=4",
        "window/handheld/orientation.android=4\nwindow/handheld/orientation=4",
    )],
)

presets = root / "export_presets.cfg"
block = pathlib.Path(__file__).with_name("preset_ios.cfg").read_text(encoding="utf-8")
text = presets.read_text(encoding="utf-8")
if 'name="iOS"' in text:
    print("[skip] export_presets.cfg 已有 iOS 预设")
else:
    presets.write_text(text.rstrip("\n") + "\n\n" + block.strip("\n") + "\n", encoding="utf-8", newline="\n")
    print("[ok] export_presets.cfg 追加 iOS 预设")

print("[done] 上游工程已改造为 iOS 可导出状态")
