# Operating Rules (READ FIRST)

You are working in a repository that treats **architecture as the source of truth**.

This repository is intentionally constrained.
Do not improvise or bypass the workflow.

---

## Authority Order (highest → lowest)

1. `architecture/selected.json`
2. Generated artifacts:
   - `ARCHITECTURE.md`
   - `interfaces/**`
   - `IMPLEMENTATION_PLAN.md`
   - `architecture_adrs/**`
3. Runtime code:
   - `src/**`
   - `tests/**`

---

## Hard Rules

- **Never hand-edit generated artifacts.**
  Generated files are overwritten by `python tools/materialize_arch.py`.

- **To change architecture or contracts:**
  1. Edit `architecture/selected.json`
  2. Run `python tools/materialize_arch.py`
  3. Run `python tools/verify.py`

- **After any change**, always run:
  - `python tools/verify.py`
  - `python -m pytest`

- If verification fails:
  - Fix **runtime code**, not generated files  
  - Only modify generated artifacts by changing `architecture/selected.json` and regenerating

---

## Goal of This Repository

Bootstrap and evolve a **local Python demo** that proves:

- Architecture is defined in `architecture/selected.json`
- Contracts are generated from architecture
- Runtime code is constrained by those contracts
- Verification enforces compliance

---

## Scope Constraints

- Everything must run **locally**
- No cloud services
- Use:
  - FastAPI
  - SQLite
  - In-process async queue
- Focus on correctness and enforcement, not production deployment

---

## If You Are Unsure

Stop and re-read this file.
Breaking these rules is a bug.
