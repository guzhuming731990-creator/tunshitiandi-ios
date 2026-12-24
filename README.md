# 吞食天地 HD-2D · iOS 构建

把上游 [Quantum-Links/TunShiTianDi.Godot](https://github.com/Quantum-Links/TunShiTianDi.Godot)（Godot 4.8，纯 GDScript，gl_compatibility）构建成未签名 IPA，便于在 iPhone 上用 SideStore / AltStore 自签安装。

## 为什么不直接导出

- Godot 的 iOS 导出必须在 macOS + Xcode 上完成，Windows 上只能生成 Xcode 工程。
- 免费 Apple ID 无法签 IPA，只能拿到未签名包，在设备上用 SideStore 现场签名。

所以这里用 GitHub Actions 的 macOS runner 出包。

## 流水线做了什么

1. 拉取上游源码。
2. `ios/patch_ios.py` 做三处改造（每处带存在性校验）：
   - `game_display.gd`、`touch_controls.gd`：触屏判定从 `OS.has_feature("android")` 扩展到 `ios`，否则 iPhone 上不会出现虚拟方向盘和 A/B 键。
   - `project.godot`：补 `display/window/handheld/orientation=4`（传感器横屏），iOS 读的是这一项，上游只给 Android 覆盖过。
   - 追加 iOS 导出预设（`application/export_project_only=true`，只生成 Xcode 工程）。
3. 下载 Godot 4.8 编辑器与导出模板，headless 导入资源。
4. `--export-release "iOS"` 生成 Xcode 工程。
5. `xcodebuild ... CODE_SIGNING_ALLOWED=NO` 编译出未签名的 `.app`。
6. 打包 `Payload/xxx.app` 为 `.ipa`，上传 artifact 并发布 Release。

## 用法

推送 `main` 会自动构建，也可在 Actions 页手动 Run workflow。产物在 Releases 里，文件名 `TunShiTianDi-ios-unsigned.ipa`。

安装（SideStore）：把 IPA 传到手机（AirDrop / 文件 App / 下载），在 SideStore 里点 `+` 导入并安装；需要 SideStore 已用免费 Apple ID 登录并配置好 StosVPN。免费证书 7 天到期，过期前在 SideStore 里续签。

## 已知限制

- 未在真机验证：触屏、方向、存档沿用上游安卓版逻辑，但画面走 iOS 的 OpenGL ES 3.0 后端，个别特效可能需要实机微调。
- App 图标由上游 192×192 的 `icon.png` 放缩，iOS 桌面图标会略糊。
- 存档在沙盒 `user://Records`，已开启 UIFileSharingEnabled，可在「文件」App 查看并备份；卸载 App 会清空存档。
