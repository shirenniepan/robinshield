# RobinShield — 开源杀毒 MVP（类 ESET 功能的最小可用版）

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

## 路线图
- v0.2：病毒库自动更新提醒、定时扫描（Windows 任务计划）、右键菜单集成
- v0.3：VirusTotal 哈希复查（需自备 API Key）、YARA 规则支持

## 与 ESET 的差距（诚实清单）
签名库规模、云信誉、行为拦截/HIPS、漏洞防护、防火墙、内核级实时防护、驱动签名——这些都是商业产品多年积累，本项目不具备，也不会假装具备。

License: MIT
