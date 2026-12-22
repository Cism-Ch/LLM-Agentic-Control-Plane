# Area 3: Mobile Usability

- **Key Metric:** `Mobile Usability (100)`
- **Weight:** `10 / 100`

## Checklist (6 Checks)

| # | Check | What to Inspect | `PASS` Criteria | `FAIL` Criteria |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Mobile Friendly** | Responsive breakpoints (320px–430px viewports) | Layout adapts cleanly to mobile screens without overlapping elements. | Desktop-only fixed widths or broken mobile grid. |
| 2 | **Tap Targets** | Buttons, links, nav items spacing & dimensions | Interactive targets `>= 44×44px` (or `>= 48×48dp` spacing) without crowding. | Tiny or tightly packed links causing mis-taps. |
| 3 | **Text Readability** | Base font size, line height on mobile | Body text `>= 16px` (`1rem`), comfortable line height (`~1.4–1.6`), no pinch-zoom needed. | Tiny body text (`< 12px`) requiring zoom to read. |
| 4 | **Viewport Settings** | `<meta name="viewport">` in document head | `width=device-width, initial-scale=1` present; zoom not disabled (`user-scalable=no` avoided). | Missing viewport meta tag or fixed-width viewport. |
| 5 | **No Horizontal Scroll** | `document.documentElement.scrollWidth <= window.innerWidth` | Zero horizontal overflow at `375px` and `320px` widths. | Horizontal scrollbar caused by wide tables/images/containers. |
| 6 | **Mobile UX Flow** | Mobile menu, modals, sticky bars, forms | Navigation drawer, forms, and CTAs work smoothly with touch input. | Uncloseable modals, off-screen menus, or blocked inputs. |
