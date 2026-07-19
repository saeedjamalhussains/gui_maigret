from pathlib import Path

from setuptools import find_packages, setup


ROOT = Path(__file__).parent
README = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""


setup(
    name="maigret-gui",
    version="0.1.0",
    description="A PyQt6 desktop client for Maigret's async username search API.",
    long_description=README,
    long_description_content_type="text/markdown",
    py_modules=["main"],
    packages=find_packages(),
    include_package_data=True,
    install_requires=["PyQt6>=6.10.0", "maigret"],
    entry_points={"console_scripts": ["maigret-gui=main:main"]},
)
