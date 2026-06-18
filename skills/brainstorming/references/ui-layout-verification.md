# UI layout verification notes

Source: PrimarySchoolMathematics web UI adjustment session.

## Verified practices
- Always judge UI changes by the actual rendered page, not only by source code or accessibility tree.
- For app-like layouts, verify the target viewport(s) with browser/device emulation; here the critical mobile check was 390×844.
- When narrowing a page to a single task flow, keep the primary entry point visible on desktop, but hide it on mobile if it disrupts the app-style experience.
- Use `overflow: hidden` on `html`, `body`, and the app root when the product should behave like a fixed-height web app.
- For math layouts, watch for:
  - answer-placeholder vertical drift vs. number baseline
  - `0 / 0` counter alignment
  - cramped `999 + 999` spacing on small screens
- Prefer shared styles and Element Plus primitives; if a layout still looks off, adjust the shared math cell rather than adding one-off per-screen hacks.

## Common layout fixes that worked
- `font-variant-numeric: tabular-nums` for counters like `0/0`.
- `align-items: center` in horizontal math rows when baseline alignment makes the answer placeholder float.
- Slightly tighter `padding` and `gap` on mobile/iPad, but keep the Generate entry on desktop.
- Hide the floating Generate button only on small screens with a media query.
- Use `min-width: 0` and `white-space: nowrap` to keep wide numbers from pushing layout apart.
