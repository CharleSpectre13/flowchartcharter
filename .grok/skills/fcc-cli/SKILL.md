---
name: fcc-cli
description: FlowChartCharter Phase 6 developer CLI — fcc run/monitor/sync/audit-film via Typer+Rich, CharterHub ecosystem, offline-safe local mode. Triggers on fcc, typer, rich, charterhub, show hn.
---

# fcc CLI

```bash
fcc --local run library/secops_vulnerability_audit.yaml
fcc run library/secops_vulnerability_audit.yaml --local
fcc first-day --local
fcc --local first-day
fcc analytic scoreboard --contracts examples/analytic/sample_contracts.yaml --observations examples/analytic/sample_observations.json --local
fcc analytic root-cause --contracts examples/analytic/sample_contracts.yaml --observations examples/analytic/sample_observations.json --local
fcc monitor --once
fcc sync
fcc audit-film
```

`--local` is accepted both before and after the subcommand.

Entry: `flowchartcharter.fcc_cli:run` (pyproject scripts.fcc)
