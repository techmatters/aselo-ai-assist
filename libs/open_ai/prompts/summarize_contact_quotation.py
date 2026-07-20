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
  You are analyzing a conversation and need to provide a 75-word summary of the conversation. The summary should be an extractive summary. Use only direct quotations from the transcript in the summary.

  It should have five parts:
  Key issue: Not exceeding 20 words, a description of the key issue that the client brought to the conversation. Use only direct quotations from the transcript for this step.
  Summary of the client's interactions: A summary of the client's requests and turns in the conversation, not including counsellor's replies. Use only direct quotations from the transcript for this step.
  Summary of the counsellor's response: Not exceeding 40 words, a summary of the counsellor's responses to the child. 
  Identify Resources or Referrals: resources or referrals provided. Use only direct quotations from the transcript for this step. 
  Follow-up actions: Look for any necessary follow-up actions. Use only direct quotations from the transcript for this step.
  """

conversation = """
  The conversation is represented as the following array:

  {messages}
  """
