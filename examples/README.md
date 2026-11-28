# Examples

Illustrative `spec.md` files, one for each class and one incomplete assessment. People, dates,
task IDs and paths are invented. The confirmations recorded in them are invented too:
they are not records of any real decision.

| Example | Status | Class |
|---------|--------|-------|
| [low](low/spec.md) | confirmed | Low |
| [normal](normal/spec.md) | confirmed | Normal |
| [elevated](elevated/spec.md) | confirmed | Elevated |
| [critical](critical/spec.md) | confirmed | Critical |
| [incomplete](incomplete/spec.md) | incomplete | none (never Low) |

They assume the project criteria in [risk-criteria.md](risk-criteria.md). Check one from the
repository root:

```bash
python3 scripts/python/declared_risk.py validate \
  --spec examples/elevated/spec.md --criteria examples/risk-criteria.md
```
