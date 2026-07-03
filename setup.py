"""
Ansible AAP 2.7 SyncPack Setup
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ansible_aap_syncpack",
    version="2.0.0",
    author="ScienceLogic, Inc",
    author_email="support@sciencelogic.com",
    description="SL1 SyncPack for Red Hat Ansible Automation Platform 2.7+",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://www.sciencelogic.com",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: System Administrators",
        "Topic :: System :: Monitoring",
        "Topic :: System :: Systems Administration",
        "License :: Other/Proprietary License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "base_steps_syncpack>=1.3.2",
        "jinja2>=3.0.0",
        "requests>=2.28.0",
        "sl1_notifications_base>=1.0.3",
        "oauthlib>=3.2.0",
        "paramiko>=2.7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "black>=22.0.0",
            "pylint>=2.13.0",
        ],
    },
    package_data={
        "ansible_aap_syncpack": [
            "apps/*.json",
            "configs/*.json",
            "meta.json",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords=[
        "ansible",
        "aap",
        "automation",
        "controller",
        "sciencelogic",
        "sl1",
        "syncpack",
        "oauth2",
        "platform gateway"
    ],
    project_urls={
        "Documentation": "https://docs.sciencelogic.com",
        "Source": "https://github.com/sciencelogic/ansible-aap-syncpack",
        "Tracker": "https://github.com/sciencelogic/ansible-aap-syncpack/issues",
    },
)
