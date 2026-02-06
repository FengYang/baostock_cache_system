from setuptools import setup, find_packages

setup(
    name="baostock_cache_system",
    version="1.0.0",
    description="BaoStock数据缓存系统 - 本地多级缓存机制",
    author="Yang Feng",
    author_email="yangfeng0537@163.com",
    packages=find_packages(),
    install_requires=[
        "pandas>=1.3.0",
        "numpy>=1.20.0",
        "baostock>=0.8.8",
        "pyyaml>=6.0"
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "black>=21.0",
            "flake8>=4.0"
        ]
    },
    entry_points={
        "console_scripts": [
            "baostock-cache=baostock_cache_system.cli:main"
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
)