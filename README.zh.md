# Zeroplus Studio

[English](README.en.md) · [Français](README.md) · [Español](README.es.md) · [Русский](README.ru.md) · [简体中文](README.zh.md)

Zeroplus Studio 用于配置带有 **0c12:0e19** USB 接收器的 **Steelplay / Lexip Metaltech Slim Pack JVAMUL00153** 手柄。你可以实时测试按键，并在 Linux 中全局应用配置。HID-BPF 将扳机和右摇杆分开，无需修改固件。

## 双击安装

[**下载适用于 64 位 Linux 的 Zeroplus Studio 1.0.0 (.deb)**](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb) · [SHA-256](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb.sha256)

1. 在 Linux Mint 22 或 Ubuntu 24.04 **amd64** 上下载软件包并双击。如果打开的是压缩包管理器，请选择**打开方式 → 软件包安装器**。
2. 点击**安装**并完成系统认证。请保持联网以下载依赖项。HID-BPF 过滤器已预编译，安装后再插入接收器也可以。
3. 从应用菜单打开 **Zeroplus Studio**，按 **Options + Home**，然后测试**叉键**。接下来请看第 4 节。

内核必须支持 HID-BPF struct_ops 和 BTF。软件包允许 `seat0` 上当前活动的本地账户使用服务。如果以前手动安装过，请先使用原有卸载程序。下方第 2、3、8 节适用于源码安装。要卸载软件包，请使用软件管理器或运行 `sudo apt remove zeroplus-studio`。个人配置将保留。

![Zeroplus Studio · FPS](docs/zh-0.png)

## 1. 兼容性与准备

这是一个实验性社区项目，适用于支持 systemd、udev、GTK 3 和 HID-BPF struct_ops 的 **Linux x86-64**。手柄已在 Linux Mint 22.3 和 7.0.0-44-generic 内核上测试。安装脚本已通过模拟测试，尚未在第二台电脑上完整安装验证。

1. 退出 Steam 和游戏。只连接一个接收器。数据线用于充电。
2. 按 **Options + Home (PS)** 启用电脑模式，然后按**叉键**。即使手柄休眠，Linux 也可能检测到接收器。
3. 执行以下命令。驱动应为 `hid-generic`，三项内核选项均应为 `y`，原始描述符必须完全一致。其他硬件版本需要单独验证。

```bash
uname -r
lsusb -d 0c12:0e19
grep -E '^CONFIG_(HID_BPF|BPF_SYSCALL|DEBUG_INFO_BTF)=' /boot/config-$(uname -r)
ls -l /sys/bus/hid/devices/0003:0C12:0E19.*/driver
test -r /sys/kernel/btf/vmlinux && echo BTF-OK
stat -f -c %T /sys/fs/bpf
```

## 2. 在 Linux Mint 或 Ubuntu 上安装

请使用运行 Studio 的桌面账户。Linux 工具包必须与当前运行的内核匹配。如果发行版单独提供 `bpftool`，请安装对应软件包。若中文显示为方框，请安装 `fonts-noto-cjk`。

```bash
sudo apt update
sudo apt install git build-essential clang python3 python3-gi python3-gi-cairo python3-cairo python3-libevdev gir1.2-gtk-3.0 libbpf1 desktop-file-utils xdg-user-dirs usbutils evtest
sudo apt install linux-tools-common "linux-tools-$(uname -r)"
bpftool version
```

运行前请检查脚本。`check.sh` 会编译过滤器并执行离线测试，不会更改系统服务。`install.sh` 会再次测试，并在安装系统服务时请求 sudo 权限。请**直接运行，不要在命令前加 sudo**。如果检测到以前的启动器或修复程序，请先按旧版说明卸载。

```bash
git clone https://github.com/StarlightShade15/zeroplus-studio.git
cd zeroplus-studio
cmp backend/original.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
./check.sh
./install.sh
```

## 3. 首次启动与语言

从应用菜单打开 **Zeroplus Studio**，或允许启动桌面快捷方式。打开配置旁的 **⋮** 菜单，选择**语言**，然后重新打开应用。首次运行时会使用系统语言，不支持时使用英语。已保存的配置名称不会更改。

### 启动与验证

```bash
systemctl is-active zeroplus-studio.socket zeroplus-effects.socket zeroplus-effects.service
systemctl status 'zeroplus-p4@*.service' --no-pager
cmp backend/fixed.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
/usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

```bash
ZEROPLUS_LANG=zh /usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

## 4. 创建配置与调整控制

1. 选择 **FPS → 新建**，为副本命名。**保存**将设置写入磁盘。**应用**还会在 Linux 全局启用配置，关闭窗口后依然有效。快捷键为 Ctrl+N、Ctrl+S 和 Ctrl+Enter。
2. **扳机** — 需要立即射击时，选择即时模式并把起始阈值设为 0%。收到第一个正值后，L2 和 R2 立即达到 100%。如需逐渐加速，请选择**竞速**，分别调整两个扳机的起始阈值和满量程阈值。
3. **摇杆** — 将死区调大到刚好消除漂移。建议从 100% 灵敏度开始，根据需要反转 X 或 Y 轴。
4. **按键** — 点击图中的按键并选择目标，两者功能将互换。点击**恢复按键顺序**，然后点击**应用**即可恢复。
5. 仪表显示 Linux 当前收到的事件。图中的灯条仅预览请求的颜色。教程截图使用模拟输入。

## 5. 灯光与振动

![Zeroplus Studio · LED](docs/zh-3.png)

- **效果 → LED** — 点击颜色或 **RGB 循环**预览四秒。速度范围为每分钟 1 到 45 次，调整后点击应用。每分钟 5 次时，一轮为 12 秒。手柄可能无法显示所有中间亮度和颜色，正弦渐变仍可能出现跳变。最近一次回退后，实体灯条是否正常尚待确认。
- **自由试色**会保持所选颜色，直到再次选择。保持不变可能保留最后一次发送的颜色。
- **振动** — 分别调整并测试左右马达，再同时测试。在**按下时振动**中选择按键，例如 R2，将时长设为 160 毫秒后应用。每次按压产生一次振动。此功能独立于游戏原生力反馈。
- 若无响应，请先检查电脑模式和实时输入，再尝试 **USB 设置 → 分开 · USB**。命令发送成功并不保证手柄已实际响应。

## 6. 在 Linux 和游戏中验证

使用默认映射。运行 `evtest`，选择 **ZEROPLUS P4 Wireless Controller**。每次只测试一个动作，然后回到中立位置。按住 R1 再按 R2，然后依次松开。两个按键均不应使右摇杆移动。静止时可能有少量噪声。

```bash
evtest
```

| 操作 | Linux 事件 |
|---|---|
| R1 | `BTN_TR` (311) |
| R2 | `BTN_TR2` (313) + `ABS_RZ` (5) |
| 右摇杆 X | `ABS_RX` (3) |
| 右摇杆 Y | `ABS_RY` (4) |
| L1 | `BTN_TL` (310) |
| L2 | `BTN_TL2` (312) + `ABS_Z` (2) |
| □ | `BTN_WEST` (308) |
| △ | `BTN_NORTH` (307) |

如果事件正确但游戏中方块和三角互换，可使用下方 SDL 启动脚本并替换实际游戏路径。映射文件针对修正后测得的 GUID。有些游戏可能使用其他 GUID 或忽略该变量。在 Steam 中检查输入，比较该游戏开启与关闭 Steam 输入时的效果。安装脚本不会改写 Steam 配置。

```bash
./with-sdl.sh /path/to/game
```

## 7. 故障排除与备份

- **已检测到接收器**表示 Linux 能看到适配器。**手柄已激活**表示最近 30 秒内收到了输入。如果图中没有反应，请按 Options + Home，再按叉键，必要时重新插拔接收器。
- 查看下方服务状态和日志。更换内核后重新检查 BTF、HID-BPF 和 bpftool。不要跳过描述符检查。遇到 evdev 权限错误时，检查本地图形会话及设备 ACL。
- 复制或恢复 `~/.config/zeroplus-studio/profils.json` 前先退出 Studio。服务另外将当前设置保存在 `/var/lib/zeroplus-studio`。恢复后请重新选择并应用配置。

```bash
journalctl -b -u 'zeroplus-p4@*.service' -u 'zeroplus-studio@*.service' -u zeroplus-effects.service -n 50 --no-pager
cp -i ~/.config/zeroplus-studio/profils.json ~/zeroplus-profiles-backup.json
```

## 8. 卸载与更新

退出 Studio 和游戏，用安装时的账户在仓库目录下执行卸载命令。脚本会移除相关服务和 udev 规则，归档应用及服务状态，并保留个人配置。重新插拔接收器即可恢复原始描述符。更新时先卸载，再安装新版本。

```bash
./install.sh remove
```

## 9. 架构与测试

`backend/studio.bpf.c` 将描述符从 160 字节修正为 184 字节。`backend/filter.h` 负责转换输入。本地服务处理 32 字节输入配置和 13 字节效果设置。手动安装时，`/run` 中的套接字仅允许安装账户访问。当前配置会影响使用该手柄的 Linux 应用。可在图形会话中使用下列命令模拟输入并测试所有语言和选项卡。

```bash
for lang in en fr es ru zh; do ZEROPLUS_LANG=$lang /usr/bin/python3 -B test_ui.py; done
```
