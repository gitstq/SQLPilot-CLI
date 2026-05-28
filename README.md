<div align="center">

# 🚀 SQLPilot-CLI

**轻量级终端SQL智能查询与分析引擎**

*Lightweight Terminal SQL Intelligent Query & Analysis Engine*

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)](https://github.com/gitstq/SQLPilot-CLI)
[![Zero Dependencies](https://img.shields.io/badge/Zero-Dependencies-brightgreen.svg)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="简体中文"></a>
## 🎉 项目介绍

SQLPilot-CLI 是一款**零依赖**的轻量级终端SQL智能查询与分析引擎，专为开发者和数据分析师打造。它提供了自然语言转SQL、SQL语法高亮、查询分析优化、交互式TUI界面等强大功能，让数据库操作变得简单高效。

### ✨ 核心特性

- 🎯 **零依赖设计** - 纯Python标准库实现，无需安装任何第三方依赖
- 🗣️ **自然语言转SQL** - 支持中文/英文自然语言描述，智能生成SQL语句
- 🎨 **语法高亮** - 内置SQL语法高亮，让代码更易读
- 📊 **查询分析** - 自动分析SQL复杂度，提供优化建议
- 📜 **历史记录** - 自动保存查询历史，支持快速回溯
- 🔗 **多数据库支持** - 支持SQLite、MySQL、PostgreSQL等多种数据库
- 🖥️ **交互式TUI** - 美观的终端交互界面，操作便捷
- 📦 **开箱即用** - 单文件设计，下载即可运行

### 🚀 快速开始

#### 环境要求
- Python 3.7+
- 操作系统: Linux / macOS / Windows

#### 安装

**方式一：直接下载使用（推荐）**
```bash
# 克隆仓库
git clone https://github.com/gitstq/SQLPilot-CLI.git
cd SQLPilot-CLI

# 直接运行
python3 sqlpilot.py
```

**方式二：pip安装**
```bash
pip install sqlpilot-cli
```

**方式三：Makefile安装**
```bash
make install
```

#### 基本使用

```bash
# 启动交互式界面
sqlpilot

# 执行SQL查询
sqlpilot query "SELECT * FROM users WHERE age > 18"

# 自然语言转SQL
sqlpilot nl2sql "查询所有年龄大于18岁的用户"

# 分析SQL查询
sqlpilot explain "SELECT * FROM orders WHERE amount > 1000"

# 查看查询历史
sqlpilot history
```

### 📖 详细使用指南

#### 交互式模式

启动交互式TUI界面：
```bash
sqlpilot
```

支持的交互命令：
- `help` - 显示帮助信息
- `history` - 查看查询历史
- `clear-history` - 清空历史记录
- `nl2sql <描述>` - 自然语言转SQL
- `explain <SQL>` - 分析SQL查询
- `exit` / `quit` - 退出程序

#### 自然语言转SQL示例

```bash
# 中文描述
sqlpilot nl2sql "查询所有年龄大于18岁的用户"
# 输出: SELECT * FROM users WHERE age > 18;

sqlpilot nl2sql "查找名字包含张的用户"
# 输出: SELECT * FROM users WHERE name LIKE '%张%';

sqlpilot nl2sql "查询前10条订单记录"
# 输出: SELECT * FROM orders LIMIT 10;

# 英文描述
sqlpilot nl2sql "find users where age greater than 25"
# 输出: SELECT * FROM users WHERE age > 25;
```

#### SQL查询分析

```bash
sqlpilot explain "SELECT * FROM users WHERE age > 18"
```

输出示例：
```
🔍 SQL查询分析:

原始SQL:
SELECT * FROM users WHERE age > 18

📊 分析结果:
  查询类型: SELECT
  复杂度: SIMPLE
  涉及表: USERS

⚠️ 警告:
  • 使用 SELECT * 可能影响性能，建议明确指定需要的列

💡 优化建议:
  • 将 SELECT * 替换为具体的列名
  • 考虑添加 LIMIT 子句限制返回行数
```

#### 数据库连接管理

```bash
# 添加数据库连接
sqlpilot add-connection mydb sqlite /path/to/database.db

# 列出所有连接
sqlpilot list-connections

# 使用特定连接执行查询
sqlpilot query "SELECT * FROM users" --db mydb
```

### 💡 设计思路与迭代规划

#### 技术选型
- **纯Python实现** - 使用标准库，确保零依赖
- **正则表达式解析** - 轻量级自然语言解析
- **ANSI转义序列** - 实现终端彩色输出
- **SQLite内存数据库** - 演示和测试使用

#### 后续迭代计划
- [ ] 支持更多SQL方言（MySQL、PostgreSQL）
- [ ] 集成AI大模型，提升自然语言理解能力
- [ ] 添加查询结果导出功能（CSV、JSON）
- [ ] 支持SQL脚本批量执行
- [ ] 添加数据库Schema可视化

### 📦 打包与部署

#### 构建可执行文件

```bash
# Linux
make package-linux

# Windows
make package-windows

# macOS
make package-macos
```

#### 开发模式安装

```bash
make install-dev
```

### 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### 📄 开源协议

本项目采用 [MIT](LICENSE) 开源协议。

---

<a name="english"></a>
## 🎉 Introduction

SQLPilot-CLI is a **zero-dependency** lightweight terminal SQL intelligent query and analysis engine, designed for developers and data analysts. It provides powerful features including natural language to SQL conversion, SQL syntax highlighting, query analysis and optimization, and an interactive TUI interface, making database operations simple and efficient.

### ✨ Core Features

- 🎯 **Zero Dependencies** - Pure Python standard library implementation
- 🗣️ **Natural Language to SQL** - Support Chinese/English natural language descriptions
- 🎨 **Syntax Highlighting** - Built-in SQL syntax highlighting
- 📊 **Query Analysis** - Automatic SQL complexity analysis with optimization suggestions
- 📜 **History Tracking** - Auto-save query history
- 🔗 **Multi-Database Support** - SQLite, MySQL, PostgreSQL support
- 🖥️ **Interactive TUI** - Beautiful terminal interactive interface
- 📦 **Ready to Use** - Single file design, download and run

### 🚀 Quick Start

#### Requirements
- Python 3.7+
- OS: Linux / macOS / Windows

#### Installation

**Option 1: Direct Download (Recommended)**
```bash
git clone https://github.com/gitstq/SQLPilot-CLI.git
cd SQLPilot-CLI
python3 sqlpilot.py
```

**Option 2: pip Install**
```bash
pip install sqlpilot-cli
```

**Option 3: Makefile Install**
```bash
make install
```

#### Basic Usage

```bash
# Start interactive mode
sqlpilot

# Execute SQL query
sqlpilot query "SELECT * FROM users WHERE age > 18"

# Natural language to SQL
sqlpilot nl2sql "find all users older than 18"

# Analyze SQL query
sqlpilot explain "SELECT * FROM orders WHERE amount > 1000"

# View query history
sqlpilot history
```

### 📖 Detailed Usage Guide

#### Interactive Mode

```bash
sqlpilot
```

Supported commands:
- `help` - Show help information
- `history` - View query history
- `clear-history` - Clear history records
- `nl2sql <description>` - Natural language to SQL
- `explain <SQL>` - Analyze SQL query
- `exit` / `quit` - Exit program

#### Natural Language to SQL Examples

```bash
sqlpilot nl2sql "find users where age greater than 25"
# Output: SELECT * FROM users WHERE age > 25;

sqlpilot nl2sql "select top 10 records from orders"
# Output: SELECT * FROM orders LIMIT 10;
```

### 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the [MIT](LICENSE) License.

---

<a name="繁體中文"></a>
## 🎉 專案介紹

SQLPilot-CLI 是一款**零依賴**的輕量級終端SQL智能查詢與分析引擎，專為開發者和數據分析師打造。它提供了自然語言轉SQL、SQL語法高亮、查詢分析優化、互動式TUI界面等強大功能，讓數據庫操作變得簡單高效。

### ✨ 核心特性

- 🎯 **零依賴設計** - 純Python標準庫實現，無需安裝任何第三方依賴
- 🗣️ **自然語言轉SQL** - 支援中文/英文自然語言描述，智能生成SQL語句
- 🎨 **語法高亮** - 內置SQL語法高亮，讓代碼更易讀
- 📊 **查詢分析** - 自動分析SQL複雜度，提供優化建議
- 📜 **歷史記錄** - 自動保存查詢歷史，支援快速回溯
- 🔗 **多數據庫支援** - 支援SQLite、MySQL、PostgreSQL等多種數據庫
- 🖥️ **互動式TUI** - 美觀的終端互動界面，操作便捷
- 📦 **開箱即用** - 單文件設計，下載即可運行

### 🚀 快速開始

#### 環境要求
- Python 3.7+
- 作業系統: Linux / macOS / Windows

#### 安裝

**方式一：直接下載使用（推薦）**
```bash
git clone https://github.com/gitstq/SQLPilot-CLI.git
cd SQLPilot-CLI
python3 sqlpilot.py
```

**方式二：pip安裝**
```bash
pip install sqlpilot-cli
```

#### 基本使用

```bash
# 啟動互動式界面
sqlpilot

# 執行SQL查詢
sqlpilot query "SELECT * FROM users WHERE age > 18"

# 自然語言轉SQL
sqlpilot nl2sql "查詢所有年齡大於18歲的用戶"

# 分析SQL查詢
sqlpilot explain "SELECT * FROM orders WHERE amount > 1000"

# 查看查詢歷史
sqlpilot history
```

### 📄 開源協議

本專案採用 [MIT](LICENSE) 開源協議。

---

<div align="center">

**Made with ❤️ by SQLPilot Team**

[GitHub](https://github.com/gitstq/SQLPilot-CLI) | [Issues](https://github.com/gitstq/SQLPilot-CLI/issues) | [Stars](https://github.com/gitstq/SQLPilot-CLI/stargazers)

</div>
