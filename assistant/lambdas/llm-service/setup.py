# Copyright (C) 2025-present Technology Matters
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see https://www.gnu.org/licenses/.

# NOTE: `name` and `version` are metadata only. The source layout uses loose
# modules under src/ with no __init__.py, so find_packages() finds nothing
# and `import llm_service` does not work. Callers use path-based imports.
# TODO: package restructure.

from setuptools import find_packages, setup

setup(
    name="llm_service",
    packages=find_packages(),
    package_dir={"": "src"},
    version="0.1.0",
    description="Aselo AI Assistant: Summarization Lambda for helpline counsellors",
    author="Technology Matters",
    url="https://github.com/techmatters/aselo-ai-assist",
    license="AGPL-3.0-or-later",
    install_requires=[
        "boto3>=1.34.87",
        "aws-lambda-typing>=2.20.0",
        "requests>=2.32.3",
        "privateai-client>=4.0.0",
        "openai>=2.7.1",
        "tiktoken>=0.12.0",
    ],
)
