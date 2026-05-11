<!-- Language Switcher -->
<table>
  <tr>
    <td align="center"><a href="#简体中文"><img src="https://img.shields.io/badge/简体中文-🇨🇳-red" alt="简体中文"></a></td>
    <td align="center"><a href="#繁體中文"><img src="https://img.shields.io/badge/繁體中文-🇹🇼-orange" alt="繁體中文"></a></td>
    <td align="center"><a href="#English"><img src="https://img.shields.io/badge/English-🇺🇸-blue" alt="English"></a></td>
  </tr>
</table>

---

<h1 id="简体中文" align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0-green?style=for-the-badge" alt="Version">
  <br><br>
  🔍 HardLens
</h1>

<p align="center">
  <strong>轻量级跨平台硬件设备智能诊断引擎</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Language-Python_3.8+-blue?style=flat-square" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-brightgreen?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-0-ff69b4?style=flat-square" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Platform-Linux_|_macOS_|_Windows-lightgrey?style=flat-square" alt="Cross Platform">
  <img src="https://img.shields.io/badge/Tests-20_passed-success?style=flat-square" alt="Tests">
</p>

<p align="center">
  <a href="https://github.com/gitstq/HardLens">GitHub</a> &bull;
  <a href="#快速开始">快速开始</a> &bull;
  <a href="#核心功能">核心功能</a> &bull;
  <a href="#命令行选项">命令行选项</a> &bull;
  <a href="#项目结构">项目结构</a> &bull;
  <a href="#路线图">路线图</a>
</p>

---

## ✨ 简介

HardLens 是一个轻量级的跨平台硬件设备智能诊断引擎。它使用纯 Python 标准库编写，**零外部依赖**，能够全面检测你的 USB、PCI、存储、网络和显示设备，并生成智能健康评分与多格式诊断报告。

> 💡 **为什么选择 HardLens？**
> - 🚀 即装即用，无需安装任何第三方库
> - 🎨 精美的终端 UI，彩色输出，直观易读
> - 📊 智能健康评分，一目了然掌握系统状态
> - 📝 支持 JSON / Markdown / HTML 多格式报告导出
> - 🖥️ 完美支持 Linux、macOS、Windows 三大平台

---

## 🎯 核心功能

| 功能 | 描述 |
|:---|:---|
| 🔌 **USB 设备检测** | 枚举所有 USB 设备，包括厂商/产品信息、速度、功耗、功能、驱动状态 |
| 🖥️ **PCI 设备检测** | 扫描所有 PCI 设备，包括类别信息、驱动状态、设备能力 |
| 💾 **存储设备检测** | 检测 HDD/SSD/NVMe，包括容量、接口类型、文件系统、挂载点 |
| 🌐 **网络设备检测** | 列出所有网络接口，包括 IP/MAC 地址、链路状态、速度、错误统计 |
| 📺 **显示设备检测** | 检测显示器，包括分辨率、刷新率、连接类型、HDR 支持 |
| 📊 **智能健康评分** | 为每个设备和整体系统生成加权健康评分（0-100） |
| 📝 **多格式报告导出** | 支持 JSON、Markdown、HTML 格式，HTML 报告附带精美暗色主题 |
| 🎨 **精美终端 UI** | 彩色输出，包含健康条、设备卡片、Emoji 指示器 |
| ⚠️ **智能警告与建议** | 自动检测问题并提供可操作的建议 |
| 🖥️ **跨平台支持** | 支持 Linux、macOS、Windows，零外部依赖 |

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- 无需安装任何第三方依赖

### 安装与运行

```bash
# 克隆仓库
git clone https://github.com/gitstq/HardLens.git
cd HardLens

# 运行诊断（摘要模式）
python -m hardlens

# 详细模式，显示完整信息
python -m hardlens -v

# 导出为 JSON
python -m hardlens --export json -o report.json

# 导出为 HTML
python -m hardlens --export html -o report.html

# 导出为 Markdown
python -m hardlens --export md -o report.md

# 仅显示健康评分
python -m hardlens --score

# 紧凑列表模式
python -m hardlens --list

# 扫描特定类别
python -m hardlens --usb --storage --network
```

---

## 📋 命令行选项

| 选项 | 缩写 | 描述 |
|:---|:---|:---|
| `--verbose` | `-v` | 显示详细设备信息 |
| `--no-color` | | 禁用彩色输出 |
| `--export` | `-e` | 导出格式（json、html、md） |
| `--output` | `-o` | 输出文件路径 |
| `--score` | `-s` | 仅显示健康评分 |
| `--list` | `-l` | 紧凑列表模式显示所有设备 |
| `--usb` | | 仅扫描 USB 设备 |
| `--pci` | | 仅扫描 PCI 设备 |
| `--storage` | | 仅扫描存储设备 |
| `--network` | | 仅扫描网络设备 |
| `--display` | | 仅扫描显示设备 |
| `--version` | | 显示版本号 |

---

## 🏗️ 项目结构

```
HardLens/
├── src/hardlens/
│   ├── __init__.py          # 包初始化与版本信息
│   ├── __main__.py          # 程序入口
│   ├── cli.py               # 命令行参数解析器
│   ├── diagnostic_engine.py # 核心诊断编排器
│   ├── models.py            # 数据模型
│   ├── platform_utils.py    # 跨平台工具函数
│   ├── usb_detector.py      # USB 设备检测器
│   ├── pci_detector.py      # PCI 设备检测器
│   ├── storage_detector.py  # 存储设备检测器
│   ├── network_detector.py  # 网络设备检测器
│   ├── display_detector.py  # 显示设备检测器
│   ├── health_engine.py     # 健康评分引擎
│   ├── terminal_renderer.py # 终端 UI 渲染器
│   └── report_exporter.py   # 多格式导出器
├── tests/
│   └── test_hardlens.py     # 单元测试（20 个测试）
├── pyproject.toml           # 构建配置
├── LICENSE                  # MIT 许可证
└── README.md                # 本文件
```

---

## 🎨 设计哲学

- **零外部依赖** — 仅使用 Python 标准库，开箱即用
- **跨平台架构** — 平台特定的检测器，统一接口设计
- **模块化设计** — 清晰的关注点分离，易于扩展和维护
- **自然语言报告** — 人类可读的诊断报告，而非冰冷的原始数据
- **智能健康评分** — 基于加权类别的综合评分体系

---

## 🗺️ 路线图

| 版本 | 计划功能 |
|:---|:---|
| 🔄 v1.1 | 设备变更监控与历史记录追踪 |
| 🤖 v1.2 | AI 驱动的智能诊断分析（可选 LLM 集成） |
| 🌐 v1.3 | Web 仪表盘，支持远程监控 |
| 📈 v1.4 | 设备间对比基准测试 |
| ⏰ v1.5 | 定时诊断与告警通知 |

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！请遵循以下步骤：

1. 🍴 **Fork** 本仓库
2. 🌿 **创建** 你的特性分支：`git checkout -b feature/amazing-feature`
3. 💾 **提交** 你的更改：`git commit -m 'Add some amazing feature'`
4. 📤 **推送** 到分支：`git push origin feature/amazing-feature`
5. 🎉 **提交** Pull Request

### 贡献规范

- 请确保代码通过所有现有测试：`python -m pytest tests/`
- 遵循现有的代码风格和架构模式
- 为新功能添加相应的单元测试
- 更新相关文档

---

## 📄 许可证

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 HardLens Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <strong>HardLens Team</strong>
</p>

---
---

<h1 id="繁體中文" align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0-green?style=for-the-badge" alt="Version">
  <br><br>
  🔍 HardLens
</h1>

<p align="center">
  <strong>輕量級跨平台硬體設備智慧診斷引擎</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Language-Python_3.8+-blue?style=flat-square" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-brightgreen?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-0-ff69b4?style=flat-square" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Platform-Linux_|_macOS_|_Windows-lightgrey?style=flat-square" alt="Cross Platform">
  <img src="https://img.shields.io/badge/Tests-20_passed-success?style=flat-square" alt="Tests">
</p>

<p align="center">
  <a href="https://github.com/gitstq/HardLens">GitHub</a> &bull;
  <a href="#快速開始-1">快速開始</a> &bull;
  <a href="#核心功能-1">核心功能</a> &bull;
  <a href="#命令列選項">命令列選項</a> &bull;
  <a href="#專案結構">專案結構</a> &bull;
  <a href="#路線圖-1">路線圖</a>
</p>

---

## ✨ 簡介

HardLens 是一個輕量級的跨平台硬體設備智慧診斷引擎。它使用純 Python 標準函式庫編寫，**零外部依賴**，能夠全面檢測你的 USB、PCI、儲存、網路和顯示設備，並產生智慧健康評分與多格式診斷報告。

> 💡 **為什麼選擇 HardLens？**
> - 🚀 即裝即用，無需安裝任何第三方函式庫
> - 🎨 精美的終端 UI，彩色輸出，直觀易讀
> - 📊 智慧健康評分，一目了然掌握系統狀態
> - 📝 支援 JSON / Markdown / HTML 多格式報告匯出
> - 🖥️ 完美支援 Linux、macOS、Windows 三大平台

---

## 🎯 核心功能

| 功能 | 描述 |
|:---|:---|
| 🔌 **USB 設備檢測** | 列舉所有 USB 設備，包括廠商/產品資訊、速度、功耗、功能、驅動狀態 |
| 🖥️ **PCI 設備檢測** | 掃描所有 PCI 設備，包括類別資訊、驅動狀態、設備能力 |
| 💾 **儲存設備檢測** | 檢測 HDD/SSD/NVMe，包括容量、介面類型、檔案系統、掛載點 |
| 🌐 **網路設備檢測** | 列出所有網路介面，包括 IP/MAC 位址、連線狀態、速度、錯誤統計 |
| 📺 **顯示設備檢測** | 檢測顯示器，包括解析度、更新率、連接類型、HDR 支援 |
| 📊 **智慧健康評分** | 為每個設備和整體系統產生加權健康評分（0-100） |
| 📝 **多格式報告匯出** | 支援 JSON、Markdown、HTML 格式，HTML 報告附帶精美暗色主題 |
| 🎨 **精美終端 UI** | 彩色輸出，包含健康條、設備卡片、Emoji 指示器 |
| ⚠️ **智慧警告與建議** | 自動檢測問題並提供可操作的建議 |
| 🖥️ **跨平台支援** | 支援 Linux、macOS、Windows，零外部依賴 |

---

## 🚀 快速開始

### 環境需求

- Python 3.8 或更高版本
- 無需安裝任何第三方依賴

### 安裝與執行

```bash
# 複製倉庫
git clone https://github.com/gitstq/HardLens.git
cd HardLens

# 執行診斷（摘要模式）
python -m hardlens

# 詳細模式，顯示完整資訊
python -m hardlens -v

# 匯出為 JSON
python -m hardlens --export json -o report.json

# 匯出為 HTML
python -m hardlens --export html -o report.html

# 匯出為 Markdown
python -m hardlens --export md -o report.md

# 僅顯示健康評分
python -m hardlens --score

# 緊湊列表模式
python -m hardlens --list

# 掃描特定類別
python -m hardlens --usb --storage --network
```

---

## 📋 命令列選項

| 選項 | 縮寫 | 描述 |
|:---|:---|:---|
| `--verbose` | `-v` | 顯示詳細設備資訊 |
| `--no-color` | | 停用彩色輸出 |
| `--export` | `-e` | 匯出格式（json、html、md） |
| `--output` | `-o` | 輸出檔案路徑 |
| `--score` | `-s` | 僅顯示健康評分 |
| `--list` | `-l` | 緊湊列表模式顯示所有設備 |
| `--usb` | | 僅掃描 USB 設備 |
| `--pci` | | 僅掃描 PCI 設備 |
| `--storage` | | 僅掃描儲存設備 |
| `--network` | | 僅掃描網路設備 |
| `--display` | | 僅掃描顯示設備 |
| `--version` | | 顯示版本號 |

---

## 🏗️ 專案結構

```
HardLens/
├── src/hardlens/
│   ├── __init__.py          # 套件初始化與版本資訊
│   ├── __main__.py          # 程式進入點
│   ├── cli.py               # 命令列參數解析器
│   ├── diagnostic_engine.py # 核心診斷編排器
│   ├── models.py            # 資料模型
│   ├── platform_utils.py    # 跨平台工具函式
│   ├── usb_detector.py      # USB 設備檢測器
│   ├── pci_detector.py      # PCI 設備檢測器
│   ├── storage_detector.py  # 儲存設備檢測器
│   ├── network_detector.py  # 網路設備檢測器
│   ├── display_detector.py  # 顯示設備檢測器
│   ├── health_engine.py     # 健康評分引擎
│   ├── terminal_renderer.py # 終端 UI 渲染器
│   └── report_exporter.py   # 多格式匯出器
├── tests/
│   └── test_hardlens.py     # 單元測試（20 個測試）
├── pyproject.toml           # 建構配置
├── LICENSE                  # MIT 授權條款
└── README.md                # 本檔案
```

---

## 🎨 設計哲學

- **零外部依賴** — 僅使用 Python 標準函式庫，開箱即用
- **跨平台架構** — 平台特定的檢測器，統一介面設計
- **模組化設計** — 清晰的關注點分離，易於擴展和維護
- **自然語言報告** — 人類可讀的診斷報告，而非冰冷的原始資料
- **智慧健康評分** — 基於加權類別的綜合評分體系

---

## 🗺️ 路線圖

| 版本 | 計畫功能 |
|:---|:---|
| 🔄 v1.1 | 設備變更監控與歷史記錄追蹤 |
| 🤖 v1.2 | AI 驅動的智慧診斷分析（可選 LLM 整合） |
| 🌐 v1.3 | Web 儀表板，支援遠端監控 |
| 📈 v1.4 | 設備間對比基準測試 |
| ⏰ v1.5 | 定時診斷與告警通知 |

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！請遵循以下步驟：

1. 🍴 **Fork** 本倉庫
2. 🌿 **建立** 你的特性分支：`git checkout -b feature/amazing-feature`
3. 💾 **提交** 你的變更：`git commit -m 'Add some amazing feature'`
4. 📤 **推送** 到分支：`git push origin feature/amazing-feature`
5. 🎉 **提交** Pull Request

### 貢獻規範

- 請確保程式碼通過所有現有測試：`python -m pytest tests/`
- 遵循現有的程式碼風格和架構模式
- 為新功能新增相應的單元測試
- 更新相關文件

---

## 📄 授權條款

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 HardLens Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <strong>HardLens Team</strong>
</p>

---
---

<h1 id="English" align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0-green?style=for-the-badge" alt="Version">
  <br><br>
  🔍 HardLens
</h1>

<p align="center">
  <strong>Lightweight Cross-Platform Hardware Device Intelligent Diagnostic Engine</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Language-Python_3.8+-blue?style=flat-square" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-brightgreen?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-0-ff69b4?style=flat-square" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Platform-Linux_|_macOS_|_Windows-lightgrey?style=flat-square" alt="Cross Platform">
  <img src="https://img.shields.io/badge/Tests-20_passed-success?style=flat-square" alt="Tests">
</p>

<p align="center">
  <a href="https://github.com/gitstq/HardLens">GitHub</a> &bull;
  <a href="#quick-start">Quick Start</a> &bull;
  <a href="#core-features">Core Features</a> &bull;
  <a href="#cli-options">CLI Options</a> &bull;
  <a href="#project-structure">Project Structure</a> &bull;
  <a href="#roadmap">Roadmap</a>
</p>

---

## ✨ Introduction

HardLens is a lightweight cross-platform hardware device intelligent diagnostic engine. Written entirely with the Python standard library and **zero external dependencies**, it comprehensively detects your USB, PCI, storage, network, and display devices, generating intelligent health scores and multi-format diagnostic reports.

> 💡 **Why HardLens?**
> - 🚀 Ready to use out of the box, no third-party libraries needed
> - 🎨 Beautiful terminal UI with colorized output, intuitive and easy to read
> - 📊 Intelligent health scoring, grasp your system status at a glance
> - 📝 Support for JSON / Markdown / HTML multi-format report export
> - 🖥️ Full support for Linux, macOS, and Windows

---

## 🎯 Core Features

| Feature | Description |
|:---|:---|
| 🔌 **USB Device Detection** | Enumerate all USB devices with vendor/product info, speed, power consumption, capabilities, driver status |
| 🖥️ **PCI Device Detection** | Scan all PCI devices with class info, driver status, capabilities |
| 💾 **Storage Device Detection** | Detect HDD/SSD/NVMe with capacity, interface type, filesystem, mount points |
| 🌐 **Network Device Detection** | List all network interfaces with IP/MAC, link status, speed, errors |
| 📺 **Display Device Detection** | Detect monitors with resolution, refresh rate, connection type, HDR support |
| 📊 **Intelligent Health Scoring** | Weighted health score (0-100) for each device and overall system |
| 📝 **Multi-format Report Export** | JSON, Markdown, HTML with beautiful dark theme |
| 🎨 **Beautiful Terminal UI** | Colorized output with health bars, device cards, emoji indicators |
| ⚠️ **Smart Warnings & Recommendations** | Automatic issue detection with actionable suggestions |
| 🖥️ **Cross-Platform** | Works on Linux, macOS, Windows with zero external dependencies |

---

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- No third-party dependencies required

### Installation & Usage

```bash
# Clone the repository
git clone https://github.com/gitstq/HardLens.git
cd HardLens

# Run diagnostic (summary mode)
python -m hardlens

# Verbose mode with full details
python -m hardlens -v

# Export as JSON
python -m hardlens --export json -o report.json

# Export as HTML
python -m hardlens --export html -o report.html

# Export as Markdown
python -m hardlens --export md -o report.md

# Show only health score
python -m hardlens --score

# List all devices compactly
python -m hardlens --list

# Scan specific categories
python -m hardlens --usb --storage --network
```

---

## 📋 CLI Options

| Option | Short | Description |
|:---|:---|:---|
| `--verbose` | `-v` | Show detailed device information |
| `--no-color` | | Disable colored output |
| `--export` | `-e` | Export format (json, html, md) |
| `--output` | `-o` | Output file path |
| `--score` | `-s` | Show only health score |
| `--list` | `-l` | List all devices compactly |
| `--usb` | | Scan USB devices only |
| `--pci` | | Scan PCI devices only |
| `--storage` | | Scan storage devices only |
| `--network` | | Scan network devices only |
| `--display` | | Scan display devices only |
| `--version` | | Show version number |

---

## 🏗️ Project Structure

```
HardLens/
├── src/hardlens/
│   ├── __init__.py          # Package init with version
│   ├── __main__.py          # Entry point
│   ├── cli.py               # CLI argument parser
│   ├── diagnostic_engine.py # Core orchestrator
│   ├── models.py            # Data models
│   ├── platform_utils.py    # Cross-platform utilities
│   ├── usb_detector.py      # USB device detector
│   ├── pci_detector.py      # PCI device detector
│   ├── storage_detector.py  # Storage device detector
│   ├── network_detector.py  # Network device detector
│   ├── display_detector.py  # Display device detector
│   ├── health_engine.py     # Health scoring engine
│   ├── terminal_renderer.py # Terminal UI renderer
│   └── report_exporter.py   # Multi-format exporter
├── tests/
│   └── test_hardlens.py     # Unit tests (20 tests)
├── pyproject.toml           # Build configuration
├── LICENSE                  # MIT License
└── README.md                # This file
```

---

## 🎨 Design Philosophy

- **Zero External Dependencies** — Uses only the Python standard library, ready out of the box
- **Cross-Platform Architecture** — Platform-specific detectors with a unified interface
- **Modular Design** — Clean separation of concerns, easy to extend and maintain
- **Natural Language Reports** — Human-readable diagnostic reports, not cold raw data
- **Intelligent Health Scoring** — Comprehensive weighted scoring system by category

---

## 🗺️ Roadmap

| Version | Planned Features |
|:---|:---|
| 🔄 v1.1 | Device change monitoring & history tracking |
| 🤖 v1.2 | AI-powered diagnostic analysis (optional LLM integration) |
| 🌐 v1.3 | Web dashboard for remote monitoring |
| 📈 v1.4 | Comparative benchmarking between devices |
| ⏰ v1.5 | Scheduled diagnostics with alerting |

---

## 🤝 Contributing

We welcome and appreciate contributions of all forms! Please follow these steps:

1. 🍴 **Fork** this repository
2. 🌿 **Create** your feature branch: `git checkout -b feature/amazing-feature`
3. 💾 **Commit** your changes: `git commit -m 'Add some amazing feature'`
4. 📤 **Push** to the branch: `git push origin feature/amazing-feature`
5. 🎉 **Submit** a Pull Request

### Contribution Guidelines

- Ensure all existing tests pass: `python -m pytest tests/`
- Follow the existing code style and architecture patterns
- Add corresponding unit tests for new features
- Update relevant documentation

---

## 📄 License

This project is open source under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 HardLens Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <strong>HardLens Team</strong>
</p>
