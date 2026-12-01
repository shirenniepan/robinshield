# RobinShield — 开源杀毒（类 ESET 功能）v0.3.1

v0.3.1 修复：可疑字符串启发式不再扫 PE 可执行文件（.exe/.dll 开头为 MZ 的跳过）——v0.3.0 曾把正常软件二进制里普遍存在的 `VirtualAlloc` 等 API 名当成可疑标记，造成对 IDM 等合法程序的误报隔离。字符串标记现在只对脚本/文本类文件生效；哈希签名、EICAR、双扩展名规则不变。

v0.3 新增：**开机自启 + 每日自动运行**（见下方“设置自动运行”）。v0.2 内容保留：自动调用 ClamAV（装了就用，含 `C:\Program Files\ClamAV` 默认路径探测）、`Start-GUI.bat`、`Monitor-Downloads.bat`。

## 设置自动运行（v0.3，像 ESET 一样自己跑）
在本文件夹打开**管理员 PowerShell**，运行一次：
```powershell
powershell -ExecutionPolicy Bypass -File .\Install-AutoRun.ps1
```
它会在 Windows 任务计划里注册两个任务，之后全自动：
- `RobinShield-MonitorDownloads` — **每次登录自动启动**（隐藏窗口），全天监控“下载”文件夹，新文件自动扫描、命中自动隔离，日志在 `%USERPROFILE%\.robinshield\logs\monitor.log`
- `RobinShield-DailyScan` — **每天 12:30** 自动：先 `freshclam` 更新病毒库 → RobinShield 扫下载/桌面/文档并隔离 → ClamAV 对三个文件夹各做一次全量扫描，命中的文件移到 `.robinshield\clamscan-quarantine` 待你复核（不直接删除），日志 `daily-scan.log`；错过时间开机后会补跑

查看状态：`Get-ScheduledTask RobinShield-*`；立刻试跑每日任务：`Start-ScheduledTask -TaskName RobinShield-DailyScan`
取消自动运行：管理员 PowerShell 运行 `powershell -ExecutionPolicy Bypass -File .\Uninstall-AutoRun.ps1`

诚实说明：这是用户级任务计划，不是 ESET 那种系统服务/内核驱动——没登录时监控不运行，每日扫描在登录状态下执行。

> ⚠️ 教学/自用项目，**不能替代** ESET、Windows Defender 等商业杀毒。
> 它没有商业病毒库、没有内核驱动、没有微软签名，查杀率有限。
> 请保留 Defender 作为主力防护，把本项目当第二道手动扫描和学习工具。

## 它能做什么（v0.1 MVP）
- **手动扫描** 文件 / 文件夹：内置签名（SHA-256 + EICAR 测试签名）+ 启发式（双扩展名、可疑脚本标记）
- **可选 ClamAV 引擎**：电脑上装了 `clamscan` 时，加 `--use-clamav` 即可调用它的大病毒库扫描
- **隔离区**：命中文件移入隔离区并记录原路径/哈希/威胁名，可恢复、可彻底删除
- **文件夹实时监控**：轮询监控指定文件夹，新文件落盘自动扫描（用户态实现，非内核实时防护）
- **图形界面**：Tkinter 简易窗口（选文件/文件夹扫描、查看隔离区）
- 零第三方依赖：只用 Python 3.10+ 标准库

## Windows 上怎么跑
1. 装 Python 3.10+（python.org，安装时勾 Add to PATH）
2. 下载本仓库，解压，在该文件夹打开 PowerShell
3. （可选但推荐）装 ClamAV for Windows：https://www.clamav.net/downloads ，装完运行一次 `freshclam` 更新病毒库
4. 运行：
```powershell
python -m robinshield.cli scan C:\Users\你\Downloads
python -m robinshield.cli scan C:\path\file.exe --use-clamav --quarantine
python -m robinshield.cli monitor C:\Users\你\Downloads --quarantine
python -m robinshield.cli quarantine list
python -m robinshield.cli gui
```

## 自我验证（EICAR）
EICAR 是业界标准无害测试文件。从 eicar.org 下载官方测试文件存成 `eicar.com` 再扫描，应报 `EICAR-Test-File`。
注意：本 README 故意不写出完整的 EICAR 字符串原文——v0.1 的 README 写了原文，结果 RobinShield 扫 README 时把自己文档里的测试字符串也报了出来（v0.1.1 已修正）。这也说明内容签名扫描确实在工作：任何文件只要内含该字符串都会被检出，与真实杀毒软件的行为一致。

## Windows 安装 ClamAV（v0.2 配套）
1. 打开 https://www.clamav.net/downloads ，下载 Windows 64-bit 安装包（.msi）并安装
2. 更新病毒库：打开 `C:\Program Files\ClamAV`，用记事本以管理员身份打开 `freshclam.conf`，删掉写着 `Example` 的那一行，保存；然后在该文件夹开 PowerShell 运行 `.\freshclam.exe`，等它把病毒库下完（几百 MB，第一次较久）
3. 回到 RobinShield 文件夹，运行 `python -m robinshield.cli scan 某文件 --use-clamav` 验证；GUI 扫描会自动使用 ClamAV，无需加参数

## 路线图
- v0.3：病毒库自动更新提醒、定时扫描（Windows 任务计划）、右键菜单集成、VirusTotal 哈希复查（需自备 API Key）

## 与 ESET 的差距（诚实清单）
签名库规模、云信誉、行为拦截/HIPS、漏洞防护、防火墙、内核级实时防护、驱动签名——这些都是商业产品多年积累，本项目不具备，也不会假装具备。

License: MIT
