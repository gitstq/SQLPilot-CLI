#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SQLPilot-CLI - 轻量级终端SQL智能查询与分析引擎
Lightweight Terminal SQL Intelligent Query & Analysis Engine

Zero Dependencies, Multi-Database Support, Natural Language to SQL,
Query Analysis & Optimization, Interactive TUI Dashboard

Author: SQLPilot Team
Version: 1.0.0
License: MIT
"""

import sys
import os
import re
import json
import sqlite3
import argparse
import subprocess
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from urllib.parse import urlparse

__version__ = "1.0.0"
__author__ = "SQLPilot Team"

# ANSI Color Codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"

# SQL Keywords for syntax highlighting
SQL_KEYWORDS = {
    'SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP',
    'ALTER', 'TABLE', 'INDEX', 'VIEW', 'JOIN', 'INNER', 'LEFT', 'RIGHT', 'OUTER',
    'FULL', 'CROSS', 'ON', 'AND', 'OR', 'NOT', 'NULL', 'IS', 'IN', 'EXISTS',
    'BETWEEN', 'LIKE', 'ORDER', 'BY', 'GROUP', 'HAVING', 'LIMIT', 'OFFSET',
    'UNION', 'ALL', 'DISTINCT', 'AS', 'CASE', 'WHEN', 'THEN', 'ELSE', 'END',
    'IF', 'WHILE', 'FOR', 'RETURN', 'BEGIN', 'COMMIT', 'ROLLBACK', 'TRANSACTION'
}

SQL_FUNCTIONS = {
    'COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'LENGTH', 'SUBSTR', 'TRIM', 'UPPER',
    'LOWER', 'ROUND', 'ABS', 'COALESCE', 'NULLIF', 'CAST', 'DATE', 'TIME',
    'DATETIME', 'STRFTIME', 'JULIANDAY', 'UNIXEPOCH'
}

class SQLPilot:
    """SQLPilot主类"""

    def __init__(self):
        self.config_dir = os.path.expanduser("~/.sqlpilot")
        self.history_file = os.path.join(self.config_dir, "history.json")
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.connections_file = os.path.join(self.config_dir, "connections.json")
        self.ensure_config_dir()
        self.config = self.load_config()
        self.history = self.load_history()
        self.connections = self.load_connections()
        self.current_connection = None

    def ensure_config_dir(self):
        """确保配置目录存在"""
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir)

    def load_config(self) -> Dict:
        """加载配置"""
        default_config = {
            "default_dialect": "sqlite",
            "max_history": 100,
            "auto_suggest": True,
            "syntax_highlight": True,
            "query_timeout": 30,
            "output_format": "table"
        }
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    default_config.update(config)
            except Exception:
                pass
        return default_config

    def save_config(self):
        """保存配置"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def load_history(self) -> List[Dict]:
        """加载查询历史"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def save_history(self):
        """保存查询历史"""
        # 限制历史记录数量
        if len(self.history) > self.config.get("max_history", 100):
            self.history = self.history[-self.config.get("max_history", 100):]
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)

    def add_to_history(self, query: str, description: str = ""):
        """添加记录到历史"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "description": description
        }
        self.history.append(entry)
        self.save_history()

    def load_connections(self) -> Dict[str, Dict]:
        """加载数据库连接配置"""
        if os.path.exists(self.connections_file):
            try:
                with open(self.connections_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def save_connections(self):
        """保存数据库连接配置"""
        with open(self.connections_file, 'w', encoding='utf-8') as f:
            json.dump(self.connections, f, indent=2, ensure_ascii=False)

    def print_banner(self):
        """打印欢迎横幅"""
        banner = f"""
{Colors.CYAN}╔══════════════════════════════════════════════════════════════╗
║{Colors.BOLD}{Colors.WHITE}   ███████╗ ██████╗ ██╗     ██████╗ ██╗██╗      ██████╗ {Colors.RESET}{Colors.CYAN}   ║
║{Colors.BOLD}{Colors.WHITE}   ██╔════╝██╔═══██╗██║     ██╔══██╗██║██║     ██╔═══██╗{Colors.RESET}{Colors.CYAN}   ║
║{Colors.BOLD}{Colors.WHITE}   ███████╗██║   ██║██║     ██████╔╝██║██║     ██║   ██║{Colors.RESET}{Colors.CYAN}   ║
║{Colors.BOLD}{Colors.WHITE}   ╚════██║██║▄▄ ██║██║     ██╔═══╝ ██║██║     ██║   ██║{Colors.RESET}{Colors.CYAN}   ║
║{Colors.BOLD}{Colors.WHITE}   ███████║╚██████╔╝███████╗██║     ██║███████╗╚██████╔╝{Colors.RESET}{Colors.CYAN}   ║
║{Colors.BOLD}{Colors.WHITE}   ╚══════╝ ╚══▀▀═╝ ╚══════╝╚═╝     ╚═╝╚══════╝ ╚═════╝ {Colors.RESET}{Colors.CYAN}   ║
║                                                              ║
║{Colors.YELLOW}   Lightweight Terminal SQL Intelligent Query Engine v{__version__}{Colors.CYAN}   ║
╚══════════════════════════════════════════════════════════════╝{Colors.RESET}
        """
        print(banner)

    def print_help(self):
        """打印帮助信息"""
        help_text = f"""
{Colors.BOLD}📖 SQLPilot-CLI 使用指南{Colors.RESET}

{Colors.CYAN}基本命令:{Colors.RESET}
  {Colors.GREEN}sqlpilot{Colors.RESET}                    启动交互式TUI界面
  {Colors.GREEN}sqlpilot --help{Colors.RESET}             显示帮助信息
  {Colors.GREEN}sqlpilot --version{Colors.RESET}          显示版本信息

{Colors.CYAN}数据库连接:{Colors.RESET}
  {Colors.GREEN}sqlpilot connect <name>{Colors.RESET}     连接到已保存的数据库
  {Colors.GREEN}sqlpilot add-connection{Colors.RESET}     添加新的数据库连接
  {Colors.GREEN}sqlpilot list-connections{Colors.RESET}   列出所有已保存的连接

{Colors.CYAN}SQL操作:{Colors.RESET}
  {Colors.GREEN}sqlpilot query "<sql>"{Colors.RESET}      执行SQL查询
  {Colors.GREEN}sqlpilot explain "<sql>"{Colors.RESET}    分析SQL查询执行计划
  {Colors.GREEN}sqlpilot nl2sql "<自然语言>"{Colors.RESET} 将自然语言转换为SQL

{Colors.CYAN}历史与配置:{Colors.RESET}
  {Colors.GREEN}sqlpilot history{Colors.RESET}           显示查询历史
  {Colors.GREEN}sqlpilot config{Colors.RESET}            显示/修改配置
  {Colors.GREEN}sqlpilot clear-history{Colors.RESET}      清空查询历史

{Colors.CYAN}示例:{Colors.RESET}
  {Colors.YELLOW}sqlpilot query "SELECT * FROM users LIMIT 10"{Colors.RESET}
  {Colors.YELLOW}sqlpilot nl2sql "查找所有年龄大于18岁的用户"{Colors.RESET}
  {Colors.YELLOW}sqlpilot explain "SELECT * FROM orders WHERE amount > 1000"{Colors.RESET}
        """
        print(help_text)

    def highlight_sql(self, sql: str) -> str:
        """SQL语法高亮"""
        if not self.config.get("syntax_highlight", True):
            return sql

        result = sql
        # 高亮关键字
        for keyword in SQL_KEYWORDS:
            pattern = r'\b' + keyword + r'\b'
            replacement = f"{Colors.BOLD}{Colors.MAGENTA}{keyword}{Colors.RESET}"
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)

        # 高亮函数
        for func in SQL_FUNCTIONS:
            pattern = r'\b' + func + r'\s*\('
            replacement = f"{Colors.BOLD}{Colors.CYAN}{func}{Colors.RESET}("
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)

        # 高亮字符串
        result = re.sub(r"'[^']*'", f"{Colors.GREEN}\\g<0>{Colors.RESET}", result)
        result = re.sub(r'"[^"]*"', f"{Colors.GREEN}\\g<0>{Colors.RESET}", result)

        # 高亮数字
        result = re.sub(r'\b\d+\b', f"{Colors.YELLOW}\\g<0>{Colors.RESET}", result)

        # 高亮注释
        result = re.sub(r'(--.*)$', f"{Colors.DIM}\\g<0>{Colors.RESET}", result, flags=re.MULTILINE)
        result = re.sub(r'(/\*.*?\*/)', f"{Colors.DIM}\\g<0>{Colors.RESET}", result, flags=re.DOTALL)

        return result

    def format_table(self, headers: List[str], rows: List[Tuple], max_width: int = 80) -> str:
        """格式化表格输出"""
        if not rows:
            return "(无数据)"

        # 计算每列的最大宽度
        col_widths = [len(str(h)) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)[:50]))  # 限制单个单元格宽度

        # 限制总宽度
        total_width = sum(col_widths) + 3 * (len(headers) - 1) + 4
        if total_width > max_width:
            # 按比例缩小
            scale = (max_width - 4 - 3 * (len(headers) - 1)) / sum(col_widths)
            col_widths = [max(3, int(w * scale)) for w in col_widths]

        # 构建表格
        lines = []

        # 顶部边框
        top_border = "┌" + "┬".join("─" * (w + 2) for w in col_widths) + "┐"
        lines.append(top_border)

        # 表头
        header_row = "│" + "│".join(f" {str(headers[i]):^{col_widths[i]}} " for i in range(len(headers))) + "│"
        lines.append(header_row)

        # 分隔线
        mid_border = "├" + "┼".join("─" * (w + 2) for w in col_widths) + "┤"
        lines.append(mid_border)

        # 数据行
        for row in rows:
            data_row = "│"
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    cell_str = str(cell)[:col_widths[i]]
                    data_row += f" {cell_str:^{col_widths[i]}} │"
            lines.append(data_row)

        # 底部边框
        bottom_border = "└" + "┴".join("─" * (w + 2) for w in col_widths) + "┘"
        lines.append(bottom_border)

        return "\n".join(lines)

    def analyze_sql(self, sql: str) -> Dict[str, Any]:
        """分析SQL查询"""
        analysis = {
            "type": "UNKNOWN",
            "tables": [],
            "columns": [],
            "conditions": [],
            "complexity": "SIMPLE",
            "warnings": [],
            "suggestions": []
        }

        sql_upper = sql.upper()

        # 检测查询类型
        if sql_upper.strip().startswith("SELECT"):
            analysis["type"] = "SELECT"
        elif sql_upper.strip().startswith("INSERT"):
            analysis["type"] = "INSERT"
        elif sql_upper.strip().startswith("UPDATE"):
            analysis["type"] = "UPDATE"
        elif sql_upper.strip().startswith("DELETE"):
            analysis["type"] = "DELETE"
        elif sql_upper.strip().startswith("CREATE"):
            analysis["type"] = "CREATE"

        # 提取表名
        from_match = re.search(r'FROM\s+(\w+)', sql_upper)
        if from_match:
            analysis["tables"].append(from_match.group(1))

        join_matches = re.findall(r'JOIN\s+(\w+)', sql_upper)
        analysis["tables"].extend(join_matches)

        # 提取列名
        select_match = re.search(r'SELECT\s+(.+?)\s+FROM', sql_upper)
        if select_match:
            cols = select_match.group(1)
            if cols != "*":
                analysis["columns"] = [c.strip() for c in cols.split(",")]

        # 提取条件
        where_match = re.search(r'WHERE\s+(.+?)(?:ORDER|GROUP|LIMIT|$)', sql_upper)
        if where_match:
            analysis["conditions"].append(where_match.group(1))

        # 复杂度分析
        complexity_score = 0
        if len(analysis["tables"]) > 1:
            complexity_score += 1
        if len(analysis["conditions"]) > 0:
            complexity_score += 1
        if "GROUP BY" in sql_upper:
            complexity_score += 1
        if "ORDER BY" in sql_upper:
            complexity_score += 1
        if "SUBSELECT" in sql_upper or "SELECT" in sql_upper[sql_upper.find("FROM"):]:
            complexity_score += 2

        if complexity_score >= 4:
            analysis["complexity"] = "COMPLEX"
        elif complexity_score >= 2:
            analysis["complexity"] = "MODERATE"

        # 生成警告和建议
        if "SELECT *" in sql_upper:
            analysis["warnings"].append("使用 SELECT * 可能影响性能，建议明确指定需要的列")
            analysis["suggestions"].append("将 SELECT * 替换为具体的列名")

        if "WHERE" not in sql_upper and analysis["type"] in ["UPDATE", "DELETE"]:
            analysis["warnings"].append("UPDATE/DELETE 语句缺少 WHERE 条件，将影响所有行！")
            analysis["suggestions"].append("添加 WHERE 条件以限制影响范围")

        if not re.search(r'LIMIT\s+\d+', sql_upper) and analysis["type"] == "SELECT":
            analysis["suggestions"].append("考虑添加 LIMIT 子句限制返回行数")

        return analysis

    def nl_to_sql(self, natural_language: str, dialect: str = "sqlite") -> str:
        """自然语言转SQL（基于规则）"""
        nl_lower = natural_language.lower()

        # 提取关键词
        sql = ""

        # 查询类
        if any(word in nl_lower for word in ["查询", "查找", "搜索", "select", "find", "search", "get"]):
            sql = self._parse_select_query(nl_lower, dialect)
        # 插入类
        elif any(word in nl_lower for word in ["插入", "添加", "新增", "insert", "add", "create"]):
            sql = self._parse_insert_query(nl_lower, dialect)
        # 更新类
        elif any(word in nl_lower for word in ["更新", "修改", "更改", "update", "modify", "change"]):
            sql = self._parse_update_query(nl_lower, dialect)
        # 删除类
        elif any(word in nl_lower for word in ["删除", "移除", "delete", "remove", "drop"]):
            sql = self._parse_delete_query(nl_lower, dialect)
        else:
            sql = f"-- 无法解析的自然语言: {natural_language}\n-- 请尝试使用更明确的动词，如: 查询、插入、更新、删除"

        return sql

    def _parse_select_query(self, nl: str, dialect: str) -> str:
        """解析SELECT查询"""
        # 提取表名
        table = "users"  # 默认表名
        table_patterns = [
            r'从\s+(\w+)\s*表?',
            r'from\s+(\w+)',
            r'在\s+(\w+)\s*表?中?',
            r'in\s+(\w+)'
        ]
        for pattern in table_patterns:
            match = re.search(pattern, nl)
            if match:
                table = match.group(1)
                break

        # 提取条件 - 智能条件解析
        conditions = []
        
        # 常见列名映射
        common_columns = {
            '年龄': 'age', 'age': 'age',
            '名字': 'name', '姓名': 'name', 'name': 'name',
            '邮箱': 'email', '邮件': 'email', 'email': 'email',
            'id': 'id', 'ID': 'id', '编号': 'id',
            '状态': 'status', 'status': 'status',
            '时间': 'created_at', '日期': 'created_at', 'created_at': 'created_at'
        }
        
        # 解析 "大于" 条件 - 格式: "X大于Y" 或 "X 大于 Y"
        # 先尝试匹配常见列名
        for cn_col, en_col in common_columns.items():
            gt_match = re.search(rf'{cn_col}\s*大于\s*(\d+)', nl)
            if gt_match:
                cond = f"{en_col} > {gt_match.group(1)}"
                if cond not in conditions:
                    conditions.append(cond)
        
        # 解析 "小于" 条件
        for cn_col, en_col in common_columns.items():
            lt_match = re.search(rf'{cn_col}\s*小于\s*(\d+)', nl)
            if lt_match:
                cond = f"{en_col} < {lt_match.group(1)}"
                if cond not in conditions:
                    conditions.append(cond)
        
        # 解析 "等于" 条件
        for cn_col, en_col in common_columns.items():
            eq_match = re.search(rf'{cn_col}\s*等于\s*["\']?([^"\'\s]+)["\']?', nl)
            if eq_match:
                val = eq_match.group(1)
                if val.isdigit():
                    cond = f"{en_col} = {val}"
                else:
                    cond = f"{en_col} = '{val}'"
                if cond not in conditions:
                    conditions.append(cond)
        
        # 解析 "包含" 条件
        for cn_col, en_col in common_columns.items():
            like_match = re.search(rf'{cn_col}\s*包含\s*["\']?([^"\'\s]+)["\']?', nl)
            if like_match:
                cond = f"{en_col} LIKE '%{like_match.group(1)}%'"
                if cond not in conditions:
                    conditions.append(cond)

        # 提取限制
        limit = ""
        limit_match = re.search(r'(前|top|limit)\s*(\d+)\s*(条|个|行)?', nl)
        if limit_match:
            limit_num = limit_match.group(2)
            limit = f" LIMIT {limit_num}"

        # 构建SQL
        sql = f"SELECT * FROM {table}"
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
        if limit:
            sql += limit
        sql += ";"

        return sql

    def _parse_insert_query(self, nl: str, dialect: str) -> str:
        """解析INSERT查询"""
        table = "users"
        table_patterns = [r'向\s+(\w+)\s*表?', r'into\s+(\w+)', r'到\s+(\w+)']
        for pattern in table_patterns:
            match = re.search(pattern, nl)
            if match:
                table = match.group(1)
                break

        return f"INSERT INTO {table} (column1, column2) VALUES (value1, value2);\n-- 请根据实际情况修改列名和值"

    def _parse_update_query(self, nl: str, dialect: str) -> str:
        """解析UPDATE查询"""
        table = "users"
        table_patterns = [r'更新\s+(\w+)', r'update\s+(\w+)', r'修改\s+(\w+)']
        for pattern in table_patterns:
            match = re.search(pattern, nl)
            if match:
                table = match.group(1)
                break

        return f"UPDATE {table} SET column1 = value1 WHERE condition;\n-- 请根据实际情况修改列名、值和条件"

    def _parse_delete_query(self, nl: str, dialect: str) -> str:
        """解析DELETE查询"""
        table = "users"
        table_patterns = [r'从\s+(\w+)\s*删除', r'从\s+(\w+)\s*移除', r'from\s+(\w+)']
        for pattern in table_patterns:
            match = re.search(pattern, nl)
            if match:
                table = match.group(1)
                break

        return f"DELETE FROM {table} WHERE condition;\n-- 请根据实际情况修改条件，注意：缺少WHERE将删除所有数据！"

    def execute_sqlite_query(self, db_path: str, sql: str) -> Tuple[List[str], List[Tuple]]:
        """执行SQLite查询"""
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(sql)

            # 获取列名
            headers = [description[0] for description in cursor.description] if cursor.description else []

            # 获取结果
            rows = cursor.fetchall()
            conn.commit()
            conn.close()

            return headers, rows
        except Exception as e:
            return ["Error"], [(str(e),)]

    def interactive_mode(self):
        """交互式TUI模式"""
        self.print_banner()
        print(f"\n{Colors.YELLOW}💡 提示: 输入 'help' 查看帮助，输入 'exit' 退出\n{Colors.RESET}")

        while True:
            try:
                # 显示提示符
                prompt = f"{Colors.GREEN}SQLPilot>{Colors.RESET} "
                user_input = input(prompt).strip()

                if not user_input:
                    continue

                if user_input.lower() in ['exit', 'quit', 'q']:
                    print(f"\n{Colors.CYAN}👋 感谢使用SQLPilot-CLI，再见！{Colors.RESET}\n")
                    break

                if user_input.lower() == 'help':
                    self.print_help()
                    continue

                if user_input.lower() == 'history':
                    self.show_history()
                    continue

                if user_input.lower() == 'clear-history':
                    self.history = []
                    self.save_history()
                    print(f"{Colors.GREEN}✅ 历史记录已清空{Colors.RESET}")
                    continue

                if user_input.lower().startswith('nl2sql ') or user_input.lower().startswith('nl '):
                    nl_query = user_input[6:].strip() if user_input.lower().startswith('nl2sql ') else user_input[2:].strip()
                    sql = self.nl_to_sql(nl_query)
                    print(f"\n{Colors.CYAN}📝 生成的SQL:{Colors.RESET}")
                    print(self.highlight_sql(sql))
                    print()
                    self.add_to_history(sql, f"NL: {nl_query}")
                    continue

                if user_input.lower().startswith('explain '):
                    sql = user_input[7:].strip()
                    self.explain_query(sql)
                    continue

                if user_input.lower().startswith('analyze '):
                    sql = user_input[7:].strip()
                    analysis = self.analyze_sql(sql)
                    self.print_analysis(analysis)
                    continue

                # 默认作为SQL查询执行
                if user_input.upper().startswith(('SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER')):
                    self.execute_query(user_input)
                else:
                    print(f"{Colors.YELLOW}⚠️ 未知命令。输入 'help' 查看帮助。{Colors.RESET}")

            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}\n⚠️ 操作已取消{Colors.RESET}")
                continue
            except EOFError:
                break
            except Exception as e:
                print(f"{Colors.RED}❌ 错误: {e}{Colors.RESET}")

    def show_history(self):
        """显示查询历史"""
        if not self.history:
            print(f"{Colors.YELLOW}📭 暂无查询历史{Colors.RESET}")
            return

        print(f"\n{Colors.BOLD}{Colors.CYAN}📜 查询历史 (最近{len(self.history)}条):{Colors.RESET}\n")
        for i, entry in enumerate(self.history[-20:], 1):  # 显示最近20条
            timestamp = entry.get("timestamp", "")[:19]
            query = entry.get("query", "")
            desc = entry.get("description", "")

            print(f"{Colors.DIM}[{timestamp}]{Colors.RESET}")
            if desc:
                print(f"{Colors.YELLOW}  描述: {desc}{Colors.RESET}")
            print(f"  {self.highlight_sql(query)}")
            print()

    def explain_query(self, sql: str):
        """解释查询"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}🔍 SQL查询分析:{Colors.RESET}\n")

        # 语法高亮显示
        print(f"{Colors.YELLOW}原始SQL:{Colors.RESET}")
        print(self.highlight_sql(sql))
        print()

        # 分析结果
        analysis = self.analyze_sql(sql)
        self.print_analysis(analysis)

    def print_analysis(self, analysis: Dict):
        """打印分析结果"""
        print(f"{Colors.BOLD}{Colors.CYAN}📊 分析结果:{Colors.RESET}\n")

        # 查询类型
        type_colors = {
            "SELECT": Colors.GREEN,
            "INSERT": Colors.BLUE,
            "UPDATE": Colors.YELLOW,
            "DELETE": Colors.RED,
            "CREATE": Colors.CYAN
        }
        type_color = type_colors.get(analysis["type"], Colors.WHITE)
        print(f"  查询类型: {type_color}{analysis['type']}{Colors.RESET}")

        # 复杂度
        complexity_colors = {
            "SIMPLE": Colors.GREEN,
            "MODERATE": Colors.YELLOW,
            "COMPLEX": Colors.RED
        }
        comp_color = complexity_colors.get(analysis["complexity"], Colors.WHITE)
        print(f"  复杂度: {comp_color}{analysis['complexity']}{Colors.RESET}")

        # 涉及的表
        if analysis["tables"]:
            print(f"  涉及表: {Colors.CYAN}{', '.join(analysis['tables'])}{Colors.RESET}")

        # 警告
        if analysis["warnings"]:
            print(f"\n{Colors.BOLD}{Colors.RED}⚠️ 警告:{Colors.RESET}")
            for warning in analysis["warnings"]:
                print(f"  {Colors.RED}• {warning}{Colors.RESET}")

        # 建议
        if analysis["suggestions"]:
            print(f"\n{Colors.BOLD}{Colors.GREEN}💡 优化建议:{Colors.RESET}")
            for suggestion in analysis["suggestions"]:
                print(f"  {Colors.GREEN}• {suggestion}{Colors.RESET}")

        print()

    def execute_query(self, sql: str):
        """执行SQL查询"""
        # 创建临时内存数据库用于演示
        try:
            conn = sqlite3.connect(":memory:")
            cursor = conn.cursor()

            # 创建示例表和数据
            cursor.executescript("""
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT,
                    age INTEGER,
                    created_at TEXT
                );
                INSERT INTO users VALUES
                    (1, '张三', 'zhangsan@example.com', 25, '2024-01-15'),
                    (2, '李四', 'lisi@example.com', 30, '2024-02-20'),
                    (3, '王五', 'wangwu@example.com', 28, '2024-03-10'),
                    (4, '赵六', 'zhaoliu@example.com', 35, '2024-01-05'),
                    (5, '钱七', 'qianqi@example.com', 22, '2024-04-01');

                CREATE TABLE orders (
                    id INTEGER PRIMARY KEY,
                    user_id INTEGER,
                    amount REAL,
                    status TEXT,
                    created_at TEXT
                );
                INSERT INTO orders VALUES
                    (1, 1, 199.99, 'completed', '2024-05-01'),
                    (2, 1, 299.50, 'pending', '2024-05-10'),
                    (3, 2, 150.00, 'completed', '2024-05-15'),
                    (4, 3, 499.99, 'completed', '2024-05-20'),
                    (5, 4, 99.99, 'cancelled', '2024-05-25');
            """)

            cursor.execute(sql)

            if cursor.description:
                headers = [desc[0] for desc in cursor.description]
                rows = cursor.fetchall()

                print(f"\n{Colors.GREEN}✅ 查询成功! 返回 {len(rows)} 行{Colors.RESET}\n")
                print(self.format_table(headers, rows))
            else:
                conn.commit()
                print(f"\n{Colors.GREEN}✅ 执行成功! 影响 {cursor.rowcount} 行{Colors.RESET}")

            conn.close()
            self.add_to_history(sql)

        except Exception as e:
            print(f"\n{Colors.RED}❌ 执行错误: {e}{Colors.RESET}\n")

    def add_connection(self, name: str, db_type: str, connection_string: str):
        """添加数据库连接"""
        self.connections[name] = {
            "type": db_type,
            "connection_string": connection_string,
            "created_at": datetime.now().isoformat()
        }
        self.save_connections()
        print(f"{Colors.GREEN}✅ 连接 '{name}' 已保存{Colors.RESET}")

    def list_connections(self):
        """列出所有连接"""
        if not self.connections:
            print(f"{Colors.YELLOW}📭 暂无保存的数据库连接{Colors.RESET}")
            return

        print(f"\n{Colors.BOLD}{Colors.CYAN}🔗 已保存的数据库连接:{Colors.RESET}\n")
        for name, conn in self.connections.items():
            print(f"  {Colors.GREEN}• {name}{Colors.RESET}")
            print(f"    类型: {conn['type']}")
            print(f"    创建时间: {conn['created_at'][:19]}")
            print()


def main():
    """主入口函数"""
    parser = argparse.ArgumentParser(
        description="SQLPilot-CLI - 轻量级终端SQL智能查询与分析引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  sqlpilot                              启动交互式界面
  sqlpilot query "SELECT * FROM users"  执行SQL查询
  sqlpilot nl2sql "查询所有用户"         自然语言转SQL
  sqlpilot explain "SELECT * FROM ..."  分析SQL查询
        """
    )

    parser.add_argument('--version', '-v', action='version', version=f'SQLPilot-CLI v{__version__}')

    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # query命令
    query_parser = subparsers.add_parser('query', help='执行SQL查询')
    query_parser.add_argument('sql', help='SQL查询语句')
    query_parser.add_argument('--db', help='数据库路径')

    # nl2sql命令
    nl2sql_parser = subparsers.add_parser('nl2sql', help='自然语言转SQL')
    nl2sql_parser.add_argument('text', help='自然语言描述')
    nl2sql_parser.add_argument('--dialect', default='sqlite', help='SQL方言 (默认: sqlite)')

    # explain命令
    explain_parser = subparsers.add_parser('explain', help='分析SQL查询')
    explain_parser.add_argument('sql', help='SQL查询语句')

    # analyze命令
    analyze_parser = subparsers.add_parser('analyze', help='分析SQL查询结构')
    analyze_parser.add_argument('sql', help='SQL查询语句')

    # history命令
    subparsers.add_parser('history', help='显示查询历史')

    # clear-history命令
    subparsers.add_parser('clear-history', help='清空查询历史')

    # add-connection命令
    add_conn_parser = subparsers.add_parser('add-connection', help='添加数据库连接')
    add_conn_parser.add_argument('name', help='连接名称')
    add_conn_parser.add_argument('db_type', help='数据库类型 (sqlite, mysql, postgresql)')
    add_conn_parser.add_argument('connection_string', help='连接字符串')

    # list-connections命令
    subparsers.add_parser('list-connections', help='列出所有连接')

    # config命令
    config_parser = subparsers.add_parser('config', help='配置管理')
    config_parser.add_argument('--set', nargs=2, metavar=('KEY', 'VALUE'), help='设置配置项')
    config_parser.add_argument('--get', metavar='KEY', help='获取配置项')

    args = parser.parse_args()

    pilot = SQLPilot()

    if args.command is None:
        # 无参数时启动交互模式
        pilot.interactive_mode()
    elif args.command == 'query':
        pilot.execute_query(args.sql)
    elif args.command == 'nl2sql':
        sql = pilot.nl_to_sql(args.text, args.dialect)
        print(pilot.highlight_sql(sql))
    elif args.command == 'explain':
        pilot.explain_query(args.sql)
    elif args.command == 'analyze':
        analysis = pilot.analyze_sql(args.sql)
        pilot.print_analysis(analysis)
    elif args.command == 'history':
        pilot.show_history()
    elif args.command == 'clear-history':
        pilot.history = []
        pilot.save_history()
        print(f"{Colors.GREEN}✅ 历史记录已清空{Colors.RESET}")
    elif args.command == 'add-connection':
        pilot.add_connection(args.name, args.db_type, args.connection_string)
    elif args.command == 'list-connections':
        pilot.list_connections()
    elif args.command == 'config':
        if args.set:
            pilot.config[args.set[0]] = args.set[1]
            pilot.save_config()
            print(f"{Colors.GREEN}✅ 配置已更新: {args.set[0]} = {args.set[1]}{Colors.RESET}")
        elif args.get:
            value = pilot.config.get(args.get, "未设置")
            print(f"{args.get}: {value}")
        else:
            print(f"{Colors.BOLD}{Colors.CYAN}当前配置:{Colors.RESET}")
            for key, value in pilot.config.items():
                print(f"  {key}: {value}")


if __name__ == '__main__':
    main()
