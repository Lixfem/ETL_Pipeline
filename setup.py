from setuptools import setup, find_packages

setup(
    name="etl-pipeline",
    version="0.1.0",
    description="Industrial ETL Pipeline with Spark, Airflow, and MinIO",
    author="Africa Tech Up",
    author_email="contact@africatechup.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=[
        "pyspark>=3.5.0",
        "apache-airflow>=2.8.0",
        "pandas>=2.1.0",
        "boto3>=1.28.0",
        "minio>=7.2.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.12.0",
            "flake8>=6.1.0",
            "isort>=5.13.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "etl-pipeline=cli:main",
        ],
    },
)
