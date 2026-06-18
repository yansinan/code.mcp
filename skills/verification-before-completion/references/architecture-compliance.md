# Architecture Compliance Verification

## Context

When working on a project with a formal architecture document (ARCHITECTURE.md / DESIGN.md), every code change must be checked against the cross-layer rules BEFORE claiming completion.

## Cross-Layer Check

Use the architecture doc's cross-layer table as your checklist. For the PrimarySchoolMathematics project (ARCHITECTURE.md §1.2):

```text
V (View) can import → C (Composable) ✅ | M (Model read-only) ✅ | K (Constants) ✅
V (View) can NOT → S (Service) ❌ | U (Utils) ❌
C (Composable) can → S (Service) ✅ | U (Utils) ✅ | M (Model) ✅ | K (Constants) ✅
U (Utils) can → K (Constants) ✅ | NOTHING ELSE
```

**Key violations to catch:**
- V layer importing from `utils/` directly — must route through C layer composable
- V layer importing `database` or `services/` — must go through composable
- U layer calling C layer or S layer — U must be dependency-free (except K)

## Fix Pattern: V→U → V→C→U

When you find V directly importing from U:

1. Add the function call to the relevant C layer composable (e.g., `useAdaptiveSession`)
2. Export it as a method from the composable
3. Destructure the method in V where you consume the composable
4. Remove the direct import from V

## When to Check

At minimum:
- After adding ANY new import in a .vue file
- Before creating a PR
- After refactoring that moves code between layers

Use `search_files(pattern='import.*from.*@/utils', file_glob='*.vue')` to scan for violations.
