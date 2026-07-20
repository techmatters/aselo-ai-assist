# Aselo AI

[![Lambda CI](https://github.com/techmatters/aselo-ai-assist/workflows/Lambda%20CI/badge.svg)](https://github.com/techmatters/aselo-ai-assist/actions)

AI services for the [Aselo](https://aselo.org) helpline platform. Currently assists counsellors during and after a call, delivered as AWS Lambdas called from Twilio Flex.

Aselo is Tech Matters' open-source contact center platform for crisis intervention helplines, helping counsellors reach those in crisis and simplify their work. This repository holds the AI components that plug into it. See [aselo.org](https://aselo.org/) or [contact Aselo](https://aselo.org/contact-us/) for more information.

## Features

Provides LLM-generated summaries of helpline conversations for counsellors. Additional AI features will be added to this repository over time.

## Local development

### Requirements

- [Python 3.13](https://www.python.org/downloads/)
- [Docker](https://docs.docker.com/get-docker/)
- AWS credentials with access to a development S3 bucket and SSM Parameter Store
- An OpenAI API key
- Limina (PrivateAI) account credentials

### Setup

Install dependencies for the assistant Lambda:

```
cd assistant/lambdas/llm-service
pip install -r local-requirements.txt
```

Optionally enable the shared pre-commit hook once per clone:

```
git config core.hooksPath .githooks
```

The hook runs ruff (format + check) and detect-secrets on staged files. Install detect-secrets separately with `pip install detect-secrets`.

### Running tests

```
pytest unit-tests/
```

### Building the Lambda image

From the repository root:

```
docker build -f Dockerfile-assistant-lambda --build-arg lambda_name=llm-service -t llm-service .
```

## Additional documentation

- [CONTRIBUTING.md](./CONTRIBUTING.md) — mirror-model PR flow and AI-assist disclosure convention.
- [SECURITY.md](./SECURITY.md) — vulnerability reporting and data classification.
- [docs/decisions/](./docs/decisions/) — Architecture Decision Records.
- [LICENSE](./LICENSE) — AGPL-3.0-or-later.
