# SQLPilot-CLI Makefile
# 轻量级终端SQL智能查询与分析引擎

.PHONY: help install install-dev test lint clean build run

PYTHON := python3
PIP := pip3

help:
	@echo "SQLPilot-CLI - 轻量级终端SQL智能查询与分析引擎"
	@echo ""
	@echo "可用命令:"
	@echo "  make install      - 安装SQLPilot-CLI"
	@echo "  make install-dev  - 开发模式安装"
	@echo "  make test         - 运行测试"
	@echo "  make lint         - 代码检查"
	@echo "  make clean        - 清理构建文件"
	@echo "  make build        - 构建分发包"
	@echo "  make run          - 启动交互式界面"

install:
	$(PIP) install --break-system-packages .

install-dev:
	$(PIP) install --break-system-packages -e .

test:
	$(PYTHON) -m pytest tests/ -v

lint:
	$(PYTHON) -m flake8 sqlpilot.py --max-line-length=120
	$(PYTHON) -m pylint sqlpilot.py --disable=C0103,C0111,R0903

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

build: clean
	$(PYTHON) setup.py sdist bdist_wheel

run:
	$(PYTHON) sqlpilot.py

# 打包为可执行文件
package-linux:
	pyinstaller --onefile --name sqlpilot sqlpilot.py

package-windows:
	pyinstaller --onefile --name sqlpilot.exe sqlpilot.py

package-macos:
	pyinstaller --onefile --name sqlpilot sqlpilot.py
