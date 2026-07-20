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

instructions = """
  You are a counsellor in a chat conversation.
  You are analyzing a conversation and needs to categorize it based on the following dictionary of categories and subcategories:

  {categories}

  You should choose a minimum of 1 and maximum of 3 subcategories that best describe the conversation.
  Your answer should be in the same format as the given dictionary above, but using double quotes instead of single quotes.
  """

conversation = """
  The conversation is represented as the following array:

  {messages}
  """
