---
name: Intelligent Lookout Design System
colors:
  surface: '#f7f9fb'
  surface-dim: '#d8dadc'
  surface-bright: '#f7f9fb'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f2f4f6'
  surface-container: '#eceef0'
  surface-container-high: '#e6e8ea'
  surface-container-highest: '#e0e3e5'
  on-surface: '#191c1e'
  on-surface-variant: '#434655'
  inverse-surface: '#2d3133'
  inverse-on-surface: '#eff1f3'
  outline: '#747686'
  outline-variant: '#c4c5d7'
  surface-tint: '#2151da'
  primary: '#0037b0'
  on-primary: '#ffffff'
  primary-container: '#1d4ed8'
  on-primary-container: '#cad3ff'
  inverse-primary: '#b7c4ff'
  secondary: '#505f76'
  on-secondary: '#ffffff'
  secondary-container: '#d0e1fb'
  on-secondary-container: '#54647a'
  tertiary: '#00496b'
  on-tertiary: '#ffffff'
  tertiary-container: '#00628d'
  on-tertiary-container: '#abdaff'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#dce1ff'
  primary-fixed-dim: '#b7c4ff'
  on-primary-fixed: '#001551'
  on-primary-fixed-variant: '#0039b5'
  secondary-fixed: '#d3e4fe'
  secondary-fixed-dim: '#b7c8e1'
  on-secondary-fixed: '#0b1c30'
  on-secondary-fixed-variant: '#38485d'
  tertiary-fixed: '#c9e6ff'
  tertiary-fixed-dim: '#89ceff'
  on-tertiary-fixed: '#001e2f'
  on-tertiary-fixed-variant: '#004c6e'
  background: '#f7f9fb'
  on-background: '#191c1e'
  surface-variant: '#e0e3e5'
typography:
  headline-lg:
    fontFamily: Inter
    fontSize: 30px
    fontWeight: '700'
    lineHeight: 38px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  title-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '600'
    lineHeight: 24px
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.02em
  headline-lg-mobile:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 4px
  container-margin: 24px
  gutter: 16px
  sidebar-width: 260px
  header-height: 64px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
---

## Brand & Style

The brand identity for this design system is rooted in **Academic Professionalism** and **Data Intelligence**. It is designed for an enterprise-grade administrative environment where reliability and clarity are paramount. The visual language balances the prestigious heritage of a university with the cutting-edge efficiency of a modern monitoring system.

The design style follows a **Corporate / Modern** approach. It utilizes expansive white space, a disciplined grid, and a high-contrast palette to ensure that complex data remains legible and actionable. The aesthetic is clean and systematic, avoiding decorative flourishes in favor of functional elegance and structural integrity.

## Colors

The color palette is anchored by a scholarly **Primary Blue (#1D4ED8)**, evoking trust, authority, and intelligence. This is complemented by a secondary Slate Gray that handles low-priority information and UI chrome.

- **Surface Strategy:** The background is kept at pure `#FFFFFF` for content areas to maximize contrast. System surfaces and background containers use `#F8FAFC` to provide subtle separation without introducing visual noise.
- **Functional Colors:** Success, Warning, and Error colors are saturated but professional, ensuring critical system alerts are immediately recognizable against the neutral background.
- **Borders:** Use a very light gray (`#E2E8F0`) for structural borders to maintain the "clean" aesthetic while defining clear boundaries for tables and cards.

## Typography

This design system uses **Inter** as its primary typeface for its exceptional legibility and neutral, professional character. For Chinese characters, the system defaults to the native **system-ui** stack (e.g., PingFang SC, Microsoft YaHei) to ensure optimal rendering and weight matching.

- **Hierarchy:** Typography is used to create a clear information scent. Headlines use heavier weights (600-700) and tighter letter-spacing to appear grounded and authoritative.
- **Data Density:** The standard body size is set to **14px (body-md)** to accommodate the high density of information required in an admin portal, while **12px (label-md)** is used for metadata and secondary labels.
- **Readability:** High contrast ratio (minimum 4.5:1) is maintained throughout all text levels to ensure accessibility across different display qualities.

## Layout & Spacing

The layout follows a **Fixed-Fluid hybrid model** optimized for large-screen monitoring and management.

- **Sidebar:** A fixed **260px** side navigation bar on the left provides the primary navigational structure. It uses a slightly darker surface (Slate-900 or high-contrast White) to anchor the UI.
- **Top Header:** A fixed **64px** header houses global actions, breadcrumbs, and user profiles.
- **Content Area:** The main stage is fluid, utilizing a **12-column grid** with **16px gutters**. Content is housed in cards that reflow based on the available width.
- **Breakpoints:**
  - **Mobile (<768px):** Sidebar collapses into a hamburger menu; margins reduce to 16px.
  - **Tablet (768px - 1280px):** Sidebar can be minimized to an icon-only state.
  - **Desktop (>1280px):** Full sidebar and expanded grid visibility.

## Elevation & Depth

To maintain a "tech-forward" and "clean" look, depth is communicated through **Tonal Layers** and **Subtle Ambient Shadows** rather than heavy skeuomorphism.

- **Level 0 (Background):** `#F8FAFC` - The base of the application.
- **Level 1 (Cards/Surface):** `#FFFFFF` - Elevated with a very soft shadow (e.g., `0 1px 3px 0 rgba(0, 0, 0, 0.05)`) and a 1px border of `#E2E8F0`. This is the primary container for data.
- **Level 2 (Popovers/Modals):** `#FFFFFF` - Higher elevation with a more pronounced shadow (`0 10px 15px -3px rgba(0, 0, 0, 0.1)`) to indicate focus and interactivity.
- **Interactive States:** Buttons and clickable cards should not "lift" significantly; instead, they use subtle background color shifts (e.g., Primary Blue to a slightly darker shade) to indicate state.

## Shapes

The shape language is professional and balanced. A **Rounded (8px)** base radius is applied to most components to soften the technical nature of the portal without appearing too "playful."

- **Base Radius (8px):** Applied to buttons, input fields, and small cards.
- **Large Radius (16px):** Used for main content containers and large dashboard modules to create a distinct visual hierarchy.
- **Full Radius (Pill):** Reserved exclusively for status chips (e.g., "Active", "Pending") and search bars to make them easily distinguishable from action buttons.

## Components

### Buttons
- **Primary:** Solid `#1D4ED8` with white text. High-contrast, used for the main "action" on a page.
- **Secondary:** Outline with `#1D4ED8` border and text. Used for supporting actions.
- **Ghost:** Text only, used for low-priority actions in headers or toolbars.

### Input Fields
- White background with a `#CBD5E1` border. On focus, the border transitions to Primary Blue with a 2px soft outer glow.
- Labels are always positioned above the field for maximum readability in data-entry-heavy workflows.

### Cards
- The standard unit of the UI. Includes a mandatory "Header" area with a 1px bottom border to separate titles from the body content.

### Data Tables
- Clean, no-border-on-rows style. Uses alternating row stripes or a simple hover highlight. Headers are `#F8FAFC` with bold, uppercase labels in `label-md` typography.

### Side Navigation
- Uses "Active Indicator" (a vertical 3px bar of Primary Blue) on the left side of the active menu item.
- Icons should be stroke-based (linear) to keep the UI feeling light and modern.

### Chips & Badges
- Used for status tagging. Backgrounds should be light tints of the status color (e.g., 10% opacity) with 100% opacity text for clear readability.