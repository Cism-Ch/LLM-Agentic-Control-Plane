# Area 9: Accessibility

- **Key Metric:** `Accessibility Score (A)`
- **Weight:** `10 / 100`

## Checklist (6 Checks)

| # | Check | What to Inspect | `PASS` Criteria | `FAIL` Criteria |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Alt Text for Images** | `<img>`, `<svg>` icons, image buttons | Meaningful `alt` on informative images; `alt=""` / `aria-hidden="true"` on decorative media. | Unlabeled informative images or icon-only buttons without accessible name. |
| 2 | **Color Contrast** | Text vs background contrast ratios (WCAG AA) | Normal text `>= 4.5:1`, large text/UI components `>= 3:1`. | Low-contrast gray-on-white or unreadable button text. |
| 3 | **Keyboard Navigation** | `Tab` order, `:focus-visible` outlines, skip link, Esc on modals | Full site operable via keyboard with visible focus indicators and no traps. | `outline: none` without replacement, keyboard traps, or `div` click handlers. |
| 4 | **Readable Fonts** | Font family legibility, relative units (`rem`), zoom support (`200%`) | Clean, legible typography scaling properly at 200% browser zoom. | Tiny fixed `px` text or overlapping layout on zoom. |
| 5 | **Aria Labels** | Semantic HTML first (`<button>`, `<nav>`, `<main>`), valid ARIA | Native landmarks & `<label>`s used; valid `aria-label`/`aria-expanded` where needed. | Missing form `<label>`s, invalid ARIA roles, or clickable `<div>`s. |
| 6 | **Screen Reader Test** | Accessibility tree, live regions (`aria-live`), heading/landmark nav | Logical reading order, announced status/error updates, clean a11y tree. | Silent dynamic errors or garbled screen-reader announcement order. |
