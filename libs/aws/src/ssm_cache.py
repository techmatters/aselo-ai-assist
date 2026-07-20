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

from ssm_client import SSMClient
import time

PARAMETER_EXPIRY_MILLISECONDS = 1000 * 60 * 60

CachedSSMParameter = {"value": str, "expiry_time": int}

client = SSMClient()

cache: dict[str, CachedSSMParameter] = {}


def get_cached_parameter(name: str) -> str | None:  #
    cache_entry: CachedSSMParameter = cache.get(name)
    if cache_entry:
        if cache_entry["expiry_time"] > time.time():
            return cache_entry["value"]
        else:
            cache.pop(name)
    return None


def cache_parameter(name: str, parameter: str, expiry_period_milliseconds: int) -> None:
    cache[name] = {
        "value": parameter,
        "expiry_time": time.time() + expiry_period_milliseconds,
    }


def get_parameter(
    name: str,
    with_decryption: bool = True,
    expiry_period_milliseconds: int = PARAMETER_EXPIRY_MILLISECONDS,
) -> str:
    cached_parameter = get_cached_parameter(name)
    if cached_parameter:
        return cached_parameter

    parameter = client.get_parameter(name, with_decryption)
    cache_parameter(name, parameter, expiry_period_milliseconds)

    return parameter
