---
name: Academic Intelligence
colors:
  surface: '#f8f9ff'
  surface-dim: '#cbdbf5'
  surface-bright: '#f8f9ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#eff4ff'
  surface-container: '#e5eeff'
  surface-container-high: '#dce9ff'
  surface-container-highest: '#d3e4fe'
  on-surface: '#0b1c30'
  on-surface-variant: '#424750'
  inverse-surface: '#213145'
  inverse-on-surface: '#eaf1ff'
  outline: '#727782'
  outline-variant: '#c2c6d2'
  surface-tint: '#265fa2'
  primary: '#003465'
  on-primary: '#ffffff'
  primary-container: '#004b8d'
  on-primary-container: '#91bdff'
  inverse-primary: '#a6c8ff'
  secondary: '#566068'
  on-secondary: '#ffffff'
  secondary-container: '#dae4ee'
  on-secondary-container: '#5c666e'
  tertiary: '#5b2400'
  on-tertiary: '#ffffff'
  tertiary-container: '#7e3500'
  on-tertiary-container: '#ffa575'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#d4e3ff'
  primary-fixed-dim: '#a6c8ff'
  on-primary-fixed: '#001c3a'
  on-primary-fixed-variant: '#004786'
  secondary-fixed: '#dae4ee'
  secondary-fixed-dim: '#bec8d1'
  on-secondary-fixed: '#131d24'
  on-secondary-fixed-variant: '#3e4850'
  tertiary-fixed: '#ffdbca'
  tertiary-fixed-dim: '#ffb690'
  on-tertiary-fixed: '#341100'
  on-tertiary-fixed-variant: '#783200'
  background: '#f8f9ff'
  on-background: '#0b1c30'
  surface-variant: '#d3e4fe'
typography:
  h1:
    fontFamily: Plus Jakarta Sans
    fontSize: 36px
    fontWeight: '700'
    lineHeight: '1.2'
    letterSpacing: -0.02em
  h1-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 28px
    fontWeight: '700'
    lineHeight: '1.2'
  h2:
    fontFamily: Plus Jakarta Sans
    fontSize: 28px
    fontWeight: '600'
    lineHeight: '1.3'
  h3:
    fontFamily: Plus Jakarta Sans
    fontSize: 20px
    fontWeight: '600'
    lineHeight: '1.4'
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
  body-sm:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: '1.5'
  label-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '600'
    lineHeight: '1.2'
  label-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: '1.2'
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 4px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  container-margin: 40px
  gutter: 24px
---

## Brand & Style
The design system for the **西华师范数智瞭望系统** is anchored in the concept of "Digital Academic Clarity." It bridges the gap between traditional academic prestige and modern data intelligence. The personality is authoritative, reliable, and visionary, designed to evoke a sense of organized intelligence and forward-thinking research.

The aesthetic follows a **Corporate / Modern** style with a focus on high-legibility and data-rich environments. It utilizes substantial whitespace and a clean, white-themed interface to reduce cognitive load while providing a professional, sophisticated atmosphere for university administrators and researchers.

## Colors
The palette is centered around **University Blue** (`#004B8D`), a deep, sophisticated navy that represents stability and institutional knowledge.

- **Primary (University Blue):** Used for navigation, primary actions, and branding.
- **Secondary (Soft Azure):** A light tint used for hover states, active menu item backgrounds, and chip backgrounds to maintain a monochromatic harmony.
- **Accent (Academic Gold/Orange):** A tertiary color used sparingly for high-priority alerts or "Intelligence" markers to draw attention without breaking the blue-white theme.
- **Neutral (Slate):** Used for body text and icon symbols to ensure high contrast against white backgrounds.
- **Surface & Borders:** The interface relies on `Surface White` for card containers and `Border Gray` for structural definitions, ensuring a crisp, organized look.

## Typography
The system uses a pairing of **Plus Jakarta Sans** for headings and **Inter** for body text and data. 

- **Headlines:** Plus Jakarta Sans provides a contemporary, friendly geometric touch that softens the institutional feel of the University Blue.
- **Body & UI:** Inter is used for its exceptional legibility in data-heavy screens and dashboards, crucial for a digital intelligence system.
- **Chinese Support:** For the system title "西华师范数智瞭望系统", use a high-quality sans-serif system font stack (PingFang SC, Microsoft YaHei) to maintain visual consistency with the English sans-serif choices.

## Layout & Spacing
The layout follows a **Fixed-Fluid Hybrid Grid**. For the dashboard and data visualization layers, a 12-column grid is used with a 24px gutter. 

- **Desktop:** 12-column grid, 40px side margins, center-aligned content at a maximum width of 1440px.
- **Tablet:** 8-column grid, 24px side margins.
- **Mobile:** 4-column grid, 16px side margins.
- **Rhythm:** An 8px linear scale is used for all component spacing to ensure a consistent vertical rhythm.

## Elevation & Depth
Depth is achieved through **Tonal Layers** and **Ambient Shadows** to create a clear hierarchy on the white canvas.

1.  **Level 0 (Base):** Background color in a very light gray (`#F8FAFC`).
2.  **Level 1 (Cards):** Pure white surfaces with a soft, diffused shadow (`0 4px 6px -1px rgb(0 0 0 / 0.05)`).
3.  **Level 2 (Popovers/Modals):** Floating elements with a more pronounced shadow to indicate focus and separation from the dashboard layer.

Borders are used sparingly to define sections within cards, maintaining the clean "observation" feel of the system.

## Shapes
A "Rounded" shape language is adopted to make the technical data feel approachable and modern.

- **Standard Elements:** Buttons, inputs, and small cards use a **0.5rem (8px)** radius.
- **Large Containers:** Main content areas and large dashboard widgets use **1rem (16px)** radius.
- **Interaction Elements:** Form fields and dropdowns match the 8px radius for a cohesive visual language.

## Components

- **Buttons:** Primary buttons use a solid University Blue fill with white text. Secondary buttons use the Soft Azure background with University Blue text. All buttons have a height of 40px or 48px to maintain an accessible touch target.
- **Cards:** Data widgets are housed in cards with 16px padding and an 8px border-radius. Card titles use `h3` typography with a thin horizontal divider below them.
- **Input Fields:** Use a subtle 1px border (`#E2E8F0`). On focus, the border shifts to University Blue with a 2px soft glow shadow.
- **Chips/Status Tags:** Used for categorizing data (e.g., "Active", "Archived"). They feature a light background tint and a dark text label in `label-sm` font.
- **Data Tables:** Clean, borderless rows with a light gray hover state. The header should be sticky with a subtle background blur to maintain context during scrolling.
- **Navigation:** A sidebar navigation with a "Glassmorphism" hint or a clean solid University Blue left-bar to provide a strong anchor for the application structure.