#!/usr/bin/env python3
"""创建 Electron 应用的 wrapper，带性能优化参数"""
import sys
import plistlib
from pathlib import Path

CHROMIUM_FLAGS = [
    "--force-prefers-reduced-motion",
    "--force_high_performance_gpu",
    "--enable-gpu-rasterization",
]

def create_wrapper(app_name):
    """创建一个独立的 .app wrapper"""

    original_app = Path(f"/Applications/{app_name}.app")
    if not original_app.exists():
        print(f"✗ 未找到 /Applications/{app_name}.app")
        sys.exit(1)

    wrapper_name = f"{app_name} Pro"
    wrapper_path = Path(f"/Applications/{wrapper_name}.app")

    # 创建应用结构
    contents = wrapper_path / "Contents"
    macos = contents / "MacOS"
    resources = contents / "Resources"

    macos.mkdir(parents=True, exist_ok=True)
    resources.mkdir(parents=True, exist_ok=True)

    # 创建启动脚本
    executable = wrapper_name.replace(" ", "")
    launcher = macos / executable
    flags = " ".join(CHROMIUM_FLAGS)
    script = f'''#!/bin/bash
open -a "{app_name}" --args {flags}
'''
    launcher.write_text(script)
    launcher.chmod(0o755)

    # 创建 Info.plist
    plist = {
        "CFBundleExecutable": executable,
        "CFBundleIdentifier": f"com.custom.{app_name.lower().replace(' ', '-')}-wrapper",
        "CFBundleName": wrapper_name,
        "CFBundleDisplayName": wrapper_name,
        "CFBundleVersion": "1.0",
        "CFBundleShortVersionString": "1.0",
        "CFBundlePackageType": "APPL",
        "CFBundleIconFile": "AppIcon",
        "LSUIElement": False,
    }

    plist_path = contents / "Info.plist"
    with open(plist_path, 'wb') as f:
        plistlib.dump(plist, f)

    # 复制原应用图标
    icon_path = original_app / "Contents/Resources/electron.icns"
    if not icon_path.exists():
        icons = list((original_app / "Contents/Resources").glob("*.icns"))
        if icons:
            icon_path = icons[0]

    if icon_path.exists():
        import shutil
        shutil.copy(icon_path, resources / "AppIcon.icns")

    print(f"✓ 已创建 {wrapper_path}")
    print(f"  启动参数: {flags}")
    print(f"\n使用方法:")
    print(f"  1. 打开 Finder，找到 /Applications/{wrapper_name}.app")
    print(f"  2. 拖到 Dock 上")
    print(f"  3. 以后点击这个图标启动 {app_name}")
    print(f"\n注意: {app_name} 升级不会影响这个 wrapper")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"用法: python3 {sys.argv[0]} <应用名称>")
        print(f"示例: python3 {sys.argv[0]} Codex")
        sys.exit(1)

    create_wrapper(sys.argv[1])
