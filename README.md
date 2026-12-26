# Automated Code Review

This source review tool turns a handful of common Python mistakes into inspectable rule findings. The important detail is that the analysis parses source instead of running it.

[![Tests](https://github.com/Ykpern/automated-code-review/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/automated-code-review/actions/workflows/tests.yml)

## A mutable default and a syntax error

The sample includes `f(x=[])`, an incomplete function definition and a short valid function. The basic review reports the mutable-default issue; the severity analysis additionally distinguishes the syntax failure and routes attention by its rules.

| Evidence in report | Observed value |
| --- | --- |
| Core counts by rule (`rule_counts`) | `{"Mutable default argument": 1}` |
| Aggregate illustrative severity (`engineering_analysis.severity_total`) | `5` |
| Line-level risk records (`engineering_analysis.files`) | 3 items; first: `{"file": "bad.py", "findings": [{"line": 1, "rule": "mutable-default", "severity": 2}]}` |

`sources` maps sample filenames to Python text. The code snippets are parsed locally and not executed.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "sources": {
    "bad.py": "def f(x=[]):\n    return x",
    "syntax.py": "def incomplete(",
    "good.py": "def g():\n    return 1"
  }
}
```

## Static evidence rather than generated judgement

The review rules inspect Python syntax and configured AST patterns. A batch workflow counts rule findings and ranks files needing review. The independent AST risk index reports syntax errors, mutable defaults, bare exception handling and parameter-count findings with illustrative severity levels.

AST inspection can locate a concrete pattern and line number without executing submitted source. The numeric severity scheme is an illustrative prioritization score, not a calibrated security rating.

### AST risk index

The independent review differentiates parse failure from supported AST findings and adds severity values for each recorded rule.

```mermaid
flowchart TD
    A["Python source file"] --> B["Parse source without executing it"]
    B --> C{"AST available?"}
    C -->|No| D["Record syntax error and severity"]
    C -->|Yes| E["Inspect next AST node"]
    E --> F{"Mutable default argument?"}
    F -->|Yes| G["Add mutable-default finding"]
    F -->|No| H{"Bare exception handler?"}
    G --> H
    H -->|Yes| I["Add bare-except finding"]
    H -->|No| J{"Function has more than six positional args?"}
    I --> J
    J -->|Yes| K["Add many-parameters finding"]
    J -->|No| N{"More AST nodes?"}
    K --> N
    N -->|Yes| E
    N -->|No| L["Sort findings by line and rule"]
    D --> M["File findings"]
    L --> M
    M --> O["Aggregate severity total"]
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`review_rules.py`](review_rules.py) | Inspect static review rules | `review` |
| [`review_batch.py`](review_batch.py) | Review findings report (scenario orchestration) | `base_run`, `run` |
| [`ast_risk_index.py`](ast_risk_index.py) | Determine AST severity index | `inspect`, `analyze` |

## Boundaries of the checks

The rules cover a limited set of patterns and are not a security audit, type checker or full compiler analysis.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/automated-code-review.git
cd automated-code-review
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Verification and regression cases

[`test_ast_risk_index.py`](test_ast_risk_index.py) checks the sample invariants, including:

```python
self.assertEqual(report['severity_total'], 5)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_review_rules.py
python test_review_batch.py
python test_server.py
python test_ast_risk_index.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Add a mutable-default function, a valid function and an incomplete definition; compare the line-level evidence.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
