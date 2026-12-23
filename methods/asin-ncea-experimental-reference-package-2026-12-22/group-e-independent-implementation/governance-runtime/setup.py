from setuptools import setup, find_packages

setup(
    name="ai-governance-runtime",
    version="1.0.0",
    description="Vendor-neutral AI governance runtime",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "click>=8.0.0",
        "pyyaml>=6.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-benchmark>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "aigov=ai_governance.cli:main",
        ],
    },
)
