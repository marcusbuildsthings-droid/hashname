# hashname-cli — Agent Skill

Generate deterministic human-readable names from hashes, UUIDs, or any string input.

## Quick Reference

| Command | Example | Output |
|---------|---------|--------|
| `hashname name TEXT` | `hashname name "abc"` | `keen-spark` |
| `hashname name TEXT -w 3` | `hashname name "abc" -w 3` | `keen-cosmic-spark` |
| `hashname name TEXT --json` | `hashname name "abc" --json` | `{"input":"abc","name":"keen-spark"}` |
| `hashname batch T1 T2` | `hashname batch a b` | TSV: input\tname |
| `hashname stats` | `hashname stats` | Word list sizes |

## Key Properties

- **Deterministic**: Same input → same name, always
- **SHA-256 based**: Uses first N bytes of SHA-256 hash
- **~15K 2-word combos, ~1.8M 3-word combos**

## Common Patterns

```bash
# Label a commit
hashname name "$(git rev-parse HEAD)"

# Name a server by IP
hashname name "10.0.0.42"

# Batch from file
cat ids.txt | hashname batch --json
```
