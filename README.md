# Automated Code Review

Generate rule-based review findings for Python source.

## Overview

- AST-based mutable default detection
- Bare exception handler detection
- Line-level feedback

## Architecture

The analyzer walks the AST and returns structured comments without running the source.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Rule-based static analysis, not AI-generated review or exhaustive security assessment.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
