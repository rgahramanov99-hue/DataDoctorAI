"""Setup configuration for DataDoctor.AI API package."""
from setuptools import setup, find_packages
import os

# Read README
readme_path = os.path.join(os.path.dirname(__file__), "README.md")
if os.path.exists(readme_path):
    with open(readme_path, "r", encoding="utf-8") as fh:
        long_description = fh.read()
else:
    long_description = "DataDoctor.AI - AI-powered CRM data cleaning and deduplication API"

setup(
    name="datadoctor-ai",
    version="1.0.0",
    author="DataDoctor.AI Team",
    author_email="support@datadoctor.ai",
    description="AI-powered CRM data cleaning and deduplication API",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/DoctorAI",
    packages=find_packages(exclude=["tests", "tests.*", "examples"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pandas>=1.3",
        "python-dotenv",
        "rapidfuzz",
        "fuzzywuzzy",
        "python-Levenshtein",
        "fastapi>=0.100.0",
        "uvicorn[standard]>=0.23.0",
        "python-multipart",
        "requests",
        "pydantic>=2.0",
        "pydantic-settings",
        "click>=8.0",
    ],
    extras_require={
        "openai": ["openai>=1.0.0"],
        "embeddings": ["sentence-transformers", "annoy"],
        "dev": [
            "pytest>=7.0",
            "pytest-asyncio",
            "black",
            "flake8",
            "mypy",
            "httpx",
        ],
        "all": [
            "openai>=1.0.0",
            "sentence-transformers",
            "annoy",
            "streamlit>=1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "datadoctor=datadoctor.cli:main",
            "datadoctor-server=datadoctor.api.server:start_server",
        ],
    },
)
