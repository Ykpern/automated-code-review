# Automated Code Review

[![Tests](https://github.com/Ykpern/automated-code-review/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/automated-code-review/actions/workflows/tests.yml)

This source review tool turns a handful of common Python mistakes into inspectable rule findings. The important detail is that the analysis parses source instead of running it.

## How it works

The review rules inspect Python syntax and configured AST patterns. A batch workflow counts rule findings and ranks files needing review. The independent AST risk index reports syntax errors, mutable defaults, bare exception handling and parameter-count findings with illustrative severity levels.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/automated-code-review.git
cd automated-code-review
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`sources` maps sample filenames to Python text. The code snippets are parsed locally and not executed.

| Field | Shape in the fixture |
| --- | --- |
| `sources` | object (3 keys) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "sources": {
    "bad.py": "def f(x=[]):\n    return x",
    "syntax.py": "def incomplete(",
    "good.py": "def g():\n    return 1"
  }
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `rule_counts` | Core counts by rule | `{"Mutable default argument": 1}` |
| `engineering_analysis.severity_total` | Aggregate illustrative severity | `5` |
| `engineering_analysis.files` | Line-level risk records | 3 items; first: `{"file": "bad.py", "findings": [{"line": 1, "rule": "mutable-default", "severity": 2}]}` |

The `engineering_analysis` section comes from `ast_risk_index.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a mutable-default function, a valid function and an incomplete definition; compare the line-level evidence.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`review_rules.py`](review_rules.py) | Inspect static review rules. |
| [`review_batch.py`](review_batch.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`ast_risk_index.py`](ast_risk_index.py) | Determine AST severity index. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `ast_risk_index.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_ast_risk_index.py`](test_ast_risk_index.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['severity_total'], 5)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_review_rules.py
python test_review_batch.py
python test_server.py
python test_ast_risk_index.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The rules cover a limited set of patterns and are not a security audit, type checker or full compiler analysis.
