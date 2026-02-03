"""
Script de instalação do Nexus Launcher
"""

from setuptools import setup, find_packages
from pathlib import Path

# Ler README
readme_file = Path(__file__).parent / "README.md"
long_description = ""
if readme_file.exists():
    long_description = readme_file.read_text(encoding='utf-8')

setup(
    name="nexus-launcher",
    version="1.0.0",
    author="Noctra",
    author_email="dev.noctra@gmail.com",
    description="Launcher para jogos piratas de preferencia pra ter uma estetica parecida como um laucher ofcial",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/SimianTiger/Nexus-Laucher",
    packages=find_packages(where="src/python"),
    package_dir={"": "src/python"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Games/Entertainment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "PySide6>=6.6.0",
        "requests>=2.31.0",
        "Pillow>=10.1.0",
        "sqlalchemy>=2.0.23",
        "aiohttp>=3.9.1",
        "python-dotenv>=1.0.0",
        "pybind11>=2.11.1",
        "qasync>=0.24.1",
    ],
    entry_points={
        "console_scripts": [
            "nexus-launcher=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.json", "*.png", "*.jpg", "*.ico"],
    },
)