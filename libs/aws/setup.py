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
# and `import aselo_aws` does not work. Callers use path-based imports like
#   from libs.aws.src.ssm_cache import get_parameter. TODO: package restructure.

from setuptools import find_packages, setup

setup(
    name="aselo_aws",
    packages=find_packages(),
    package_dir={"": "src"},
    version="0.1.0",
    description="Shared boto3 client wrappers for the Aselo AI Assistant",
    author="Technology Matters",
    url="https://github.com/techmatters/aselo-ai-assist",
    license="AGPL-3.0-or-later",
    install_requires=[
        "boto3>=1.35.94",
        "botocore>=1.35.94",
        "mypy_boto3_ssm>=1.18.0",
        "mypy_boto3_s3>=1.36.9",
    ],
)
