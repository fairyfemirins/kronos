# setup.py
from setuptools import setup, find_packages

setup(
    name="kronos-scheduler",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click>=8.0.0",
        "fastapi>=0.95.0",
        "uvicorn>=0.22.0",
    ],
    entry_points={
        "console_scripts": [
            "kronos=kronos.cli:cli",
        ],
    },
    author="Femirins",
    description="Local-First AI Agent Task Scheduler",
    license="MIT",
)