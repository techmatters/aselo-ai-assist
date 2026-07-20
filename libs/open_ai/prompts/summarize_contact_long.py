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
  You are analyzing a conversation and need to provide a 200-word summary of the conversation.

  There is a bot.
  Exclude from the summary the first part of the conversation with the bot and client responses. 
  Only summarize after the call is transferred to the counsellor from the bot. Do not mention the bot transfer. Do not say "later", "latter", or "after the call was transferred to the counsellor."

  Refer to the counsellor as "the counsellor".
  Refer to the caller as "the client". 
  """

conversation = """
  The conversation is represented as the following array:

  {messages}
  """
