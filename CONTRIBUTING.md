# Contributing to aselo-ai-assist

`techmatters/aselo-ai-assist` is a public mirror of the AI assistant
component of [Aselo](https://aselo.org). Internal development happens on a private
companion repository; this repo is a mirror of that work.

## Ways to engage

- **File an issue** for bugs, feature requests, or questions.
- **Open a pull request** if you have a specific change in mind. PRs are
  uncommon here (see below for the mechanics), but welcome.
- **Fork** the repo and adapt it to your own use, under the terms of the
  AGPL-3.0-or-later license.

## What happens when you open a PR

Because this repo is a mirror of an internal `release` branch, direct
merges to `main` here would be overwritten on the next mirror push.
Instead, if we accept your change:

1. An internal maintainer pulls your branch and re-applies the commits
   on our internal repository, preserving your authorship credit.
2. The internal PR goes through normal review and eventually lands on
   the `release` branch.
3. The next mirror push brings your change into `aselo-ai-assist/main`.
4. Your original PR here is closed with a note pointing to the merged
   commit.

This is more work than a normal PR flow, so we encourage you to open an
issue first to discuss whether the change fits before you invest time.

## AI-assisted development

We use AI coding assistants during development. Commits produced with AI
help carry an `AI-Assisted: <model-id>` trailer identifying the model.
This is disclosure; AI-assisted contributions are welcome subject to
the same review standards.

## Local development

See the top-level `README.md` for setup. If you want the same local
quality gates we use internally, enable the pre-commit hook once per
clone:

```
git config core.hooksPath .githooks
```

The hook runs ruff format + check and detect-secrets on staged files.
Install detect-secrets separately: `pip install detect-secrets`.

## Security disclosures

Please follow `SECURITY.md`. Do not include credentials, tokens, real
transcripts, or personally identifying information in issues or pull
requests.
