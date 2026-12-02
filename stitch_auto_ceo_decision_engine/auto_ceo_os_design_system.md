---
name: "Auto-CEO OS — Monochrome Executive System"
description: "High-contrast Monochrome Obsidian & Crisp White design system for the Auto-CEO multi-agent executive decision engine."
---

## Overview

Auto-CEO OS is an enterprise B2B SaaS executive decision engine where four specialized AI advisors (Market, Finance, Operations, Risk) analyze corporate crises in parallel, a CEO Chair synthesizes a final board resolution, and an independent Governance Judge audits numerical faithfulness.

The visual language is **High-Contrast Minimalism** inspired by Linear, Vercel, and Raycast: razor-sharp 1px structural borders, deep obsidian surfaces in dark mode (default), crisp porcelain surfaces in light mode, tight `-0.02em` Inter headings in sentence case, and tabular JetBrains Mono for thread IDs, UTC timestamps, and faithfulness percentages. Zero emojis, zero generic royal-blue or purple gradients, and zero decorative clutter.

## Colors

Dark mode (`[data-theme="dark"]`) is the default executive polarity, using `#09090B` canvas, `#111114` primary surfaces, and `#18181C` raised controls. Light mode (`[data-theme="light"]`) shifts to `#F5F5F6` canvas, `#FFFFFF` primary surfaces, and `#E4E4E7` borders. Semantic colors are strictly reserved for governance verdicts and subtle 2px left-border advisor accents.

```yaml
colors:
  verdict-pass: "#34D399"
  verdict-review: "#F87171"
  advisor-market: "#A1A1AA"
  advisor-finance: "#F59E0B"
  advisor-operations: "#34D399"
  advisor-risk: "#FB7185"
  dark:
    canvas: "#09090B"
    surface: "#111114"
    surface-raised: "#18181C"
    on-surface: "#FAFAFA"
    on-surface-muted: "#A1A1AA"
    primary: "#FAFAFA"
    on-primary: "#09090B"
    border: "#27272A"
  light:
    canvas: "#F5F5F6"
    surface: "#FFFFFF"
    surface-raised: "#F4F4F5"
    on-surface: "#09090B"
    on-surface-muted: "#52525B"
    primary: "#09090B"
    on-primary: "#FFFFFF"
    border: "#E4E4E7"
```

## Typography

**Inter** handles all UI, navigation, and executive prose in sentence case with tight `-0.02em` tracking on headings. **JetBrains Mono** renders thread IDs, UTC clocks, timestamps, and governance faithfulness metrics with `tabular-nums`.

```yaml
typography:
  display-lg:
    fontFamily: "Inter"
    fontSize: 36px
    fontWeight: 600
    lineHeight: 42px
    letterSpacing: -0.72px
  display-lg-mobile:
    fontFamily: "Inter"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 34px
    letterSpacing: -0.56px
  headline-md:
    fontFamily: "Inter"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.4px
  title-sm:
    fontFamily: "Inter"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: -0.2px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  label-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "JetBrains Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

Desktop-first enterprise workspace built on CSS Grid and Flexbox with a fixed `236px` left sidebar and `56px` top utility bar. The War Room pairs a `400px` briefing column with a fluid executive deliberation stage. Spacing follows a strict `4px` / `8px` scale.

```yaml
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  sidebar-width: 236px
  topbar-height: 56px
```

## Elevation & Depth

Flat architectural hierarchy using crisp `1px solid` borders (`rgba(255, 255, 255, 0.11)` in dark mode, `#E4E4E7` in light mode) and subtle surface stepping (`canvas` -> `surface` -> `surface-raised`). Drop shadows are avoided except for transient overlays such as the user dropdown and slide-over detail drawer.

## Shapes

Sharp, disciplined radii suited to an executive instrument panel: `6px` for inputs, buttons, and advisor cards; `8px` for primary cards and panels; `9999px` for status pills.

```yaml
rounded:
  sm: 4px
  DEFAULT: 6px
  md: 8px
  lg: 12px
  full: 9999px
```

## Motion & Micro-interaction

Fast, mechanical transitions (`120ms ease-out`) for hover states, theme switching, and accordion/drawer reveals. Respects `prefers-reduced-motion` and animates only `opacity`, `transform`, and `color`.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  drawer-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

Direct, institutional, and audit-ready. Headings and labels use sentence case. Actions name the exact executive outcome ("Convene the board", "Copy as memo", "Export database", "New board brief"). Numbers, timestamps, and thread IDs use `tabular-nums` and UTC ISO-style formatting (`2026-12-01 17:36:10 UTC`).
