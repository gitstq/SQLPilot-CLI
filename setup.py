#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SQLPilot-CLI Setup Script
"""

from setuptools import setup, find_packages
import os

here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='sqlpilot-cli',
    version='1.0.0',
    description='轻量级终端SQL智能查询与分析引擎 | Lightweight Terminal SQL Intelligent Query & Analysis Engine',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='SQLPilot Team',
    author_email='sqlpilot@example.com',
    url='https://github.com/gitstq/SQLPilot-CLI',
    py_modules=['sqlpilot'],
    entry_points={
        'console_scripts': [
            'sqlpilot=sqlpilot:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Database',
        'Topic :: Software Development :: Libraries :: Python Modules',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Operating System :: OS Independent',
    ],
    keywords='sql cli database query analysis sqlite mysql postgresql',
    python_requires='>=3.7',
    install_requires=[],
    extras_require={
        'mysql': ['pymysql>=1.0.0'],
        'postgresql': ['psycopg2-binary>=2.9.0'],
        'enhanced': ['rich>=13.0.0', 'prompt-toolkit>=3.0.0'],
    },
    project_urls={
        'Bug Reports': 'https://github.com/gitstq/SQLPilot-CLI/issues',
        'Source': 'https://github.com/gitstq/SQLPilot-CLI',
    },
)
