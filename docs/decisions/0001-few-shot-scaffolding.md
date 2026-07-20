# ADR 0001: Remove few-shot examples scaffolding for v1 public release

Date: 2026-07-10
Status: accepted

## Context

The `libs/open_ai/` client and prompt modules originally included scaffolding
for few-shot examples: a `{few_shot_examples}` placeholder in each prompt and
a `few_shot_examples: str` parameter on `summarize_client` and
`categorize_client`. In internal evaluation, few-shot examples showed
small performance benefit for categorization, which is not part of the v1 release.

Additionally, no code path in the assistant actually assembled examples, and the
caller was inadvertently passing the prompt module object into the slot, so
production system prompts were shipping a `<module ...>` string.

## Decision

Remove the scaffolding across the prompts, `client.py`, and the
`summarize.py` call site for the open source release.

## Consequences

Cleaner API surface, and no `<module ...>` string in shipped system
prompts. If we want few-shot support later, the surface is trivial to
restore: put the placeholder back, add the parameter with a `""` default,
and supply an examples-assembly step at the call site. Do not source
examples from `RECORDING_BUCKET`; each record bundles its
`anonymisation_map`, which reverses the redaction.
