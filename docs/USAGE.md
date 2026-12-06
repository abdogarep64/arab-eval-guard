# Data and interface reference

Input files contain one UTF-8 JSON object per nonblank line. A UTF-8 BOM at the start is accepted. An empty response is valid input and produces a finding. An empty dataset is an input error.

| Field | Accepted values |
|---|---|
| response | Required string |
| dialect | egyptian, gulf, levantine or msa (default). Aliases arz, afb, apc and arb are accepted. |
| target_dialect | Alternative spelling of dialect. If both are supplied they must agree. |
| id | Unique nonempty string or integer. Required for compare. An audit uses the physical line number when omitted. |

Other JSONL fields may carry a prompt, model name or reviewer notes. A comparison aligns by exact ID and register. A numeric ID and a string with the same digits are distinct.

## Commands and exit codes

```shell
arab-eval-guard validate examples/sample.jsonl
arab-eval-guard evaluate examples/sample.jsonl --format markdown
arab-eval-guard compare examples/sample.jsonl examples/candidate.jsonl --fail-on-regression
```

Evaluate emits JSONL by default. Each line includes the ID, diagnostic flags, measurements and score. The Markdown summary counts affected responses by rule. JSON adds the per-record results. Streaming mode can emit valid rows before encountering an input error, so consumers should check the process exit status.

| Command | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|
| validate | Parsed all rows | — | Invalid input or inaccessible file |
| evaluate | All pass | At least one flag | Invalid input |
| evaluate --fail-under N | All scores at or above N | At least one score below N | Invalid input or threshold |
| compare | Valid pairs (including losses) | With --fail-on-regression if any individual score falls | Missing, duplicate, changed or unpaired IDs, invalid input |

The per-record `passed` field always means no flags. The optional threshold changes the command exit condition. ZIP-exported datasets using `target_dialect` work with the same commands.

## HTTP

Install the web extra and start the server as shown in the README. POST a JSON object to `/v1/evaluate`. The object accepts a required `response` string (up to 50,000 characters) and an optional `dialect`. A successful request returns the SDK result with HTTP 200, including any quality flags. A schema or dialect error returns HTTP 422. The local server has no user accounts or persistence. Bind it to loopback for individual use.

```json
{"response":"دلوقتي عايز أعرف إزاي أراجع النتيجة","dialect":"egyptian"}
```

## Container

```shell
docker build -t arab-eval-guard .
docker run --rm -p 127.0.0.1:8000:8000 arab-eval-guard
```
