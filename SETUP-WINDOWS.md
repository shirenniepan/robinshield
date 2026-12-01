# RobinShield — Windows 全新安装 / 换电脑恢复指南

照着做就能在一台新电脑上从零装好 RobinShield（含 ClamAV 和自动运行）。
全部做完约 15 分钟。Windows Defender 保持开启，它是主力防护，RobinShield 是二线排查工具。

## 1. 装 Python
- 从 https://www.python.org/downloads/ 下载 Python 3.12+ 并安装，安装时勾选 **Add python.exe to PATH**。
- 验证：PowerShell 里运行 `python --version` 能显示版本号。

## 2. 下载 RobinShield
- 打开 https://github.com/shirenniepan/robinshield ，点 **Code → Download ZIP**。
- 解压到一个固定位置（例如 `D:\softwaer`），记下解压出的 `robinshield-main` 文件夹路径。
- **装好自动运行之后，这个文件夹不要移动、不要改名、不要删**——计划任务指向它。

## 3. 装 ClamAV
- 从 https://www.clamav.net/downloads 下载 Windows 64 位安装包并安装，默认路径 `C:\Program Files\ClamAV`。
- 这个版本可能不带 `freshclam.conf`，需要自己建：在 `C:\Program Files\ClamAV` 里新建文本文件 `freshclam.conf`，内容两行：
  ```
  DatabaseDirectory C:\Program Files\ClamAV\database
  DatabaseMirror database.clamav.net
  ```
- 在 `C:\Program Files\ClamAV` 里新建 `database` 文件夹。
- 管理员 PowerShell 运行一次更新病毒库：
  ```powershell
  & "C:\Program Files\ClamAV\freshclam.exe"
  ```
  成功标志：daily / main / bytecode 三个库下载完成（main 第一次失败重试一次是正常的）。

## 4. 开启自动运行
在 `robinshield-main` 文件夹里开**管理员 PowerShell**，运行：
```powershell
powershell -ExecutionPolicy Bypass -File .\Install-AutoRun.ps1
```
它会注册两个计划任务并立即启动监控：
- `RobinShield-MonitorDownloads`：登录时启动，后台监控下载文件夹，命中自动隔离
- `RobinShield-DailyScan`：每天 12:30，更新病毒库 + 扫下载/桌面/文档 + ClamAV 复扫

## 5. 验证
```powershell
Get-ScheduledTask RobinShield-* | Select-Object TaskName, State
```
监控应为 `Running`，每日扫描为 `Ready`。日志在 `%USERPROFILE%\.robinshield\logs\`。

## 备注
- 隔离区在 `%USERPROFILE%\.robinshield\quarantine`，属于本机数据，不随 GitHub 迁移，也不需要迁移（里面一般是被隔离的可疑文件）。
- 想停用自动运行：在管理员 PowerShell 里运行 `.\Uninstall-AutoRun.ps1`。
- 手动使用：`Start-GUI.bat` 打开图形界面；命令行 `python -m robinshield.cli --help`。
