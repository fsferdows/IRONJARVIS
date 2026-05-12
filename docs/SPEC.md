# SPEC.md: AURUM CAPITAL PRIVATE BANKING APP

## 1) Overview
The Aurum Capital web app is a luxury digital experience tailored for high-net-worth individuals and their wealth managers. The core focus is on data clarity and premium aesthetics, using a "Quiet Luxury" design system.

## 2) Design System
### Color Palette
- **Onyx**: `#121212` (Main Background)
- **Charcoal**: `#1E1E1E` (Panel Background)
- **Aurum**: `#D4AF37` (Primary Accent for active states and CTAs)
- **Silk**: `#F5F5F0` (Typography and Light Backgrounds)
- **Mercury**: `#8E8E93` (Secondary Typography)
- **Slate**: `#2C2C2E` (Borders and Selectors)

### Typography
- **Headings**: `Editorial New` or high-quality Serif (Elegant, high contrast).
- **Body**: `Inter` or `HK Grotesk` (Clean, legible Sans-Serif).
- **Scale**:
  - H1: 48px, 1.2 line-height
  - H2: 32px, 1.3 line-height
  - Body: 16px, 1.6 line-height

### Spacing & Grid
- **Grid**: 12-column desktop grid with 80px margins.
- **Micro-Grid**: 4px base unit for all margins and paddings.
- **Radii**: 12px for main cards, 999px for pill buttons.

### Glassmorphism
- **Background Blur**: 16px.
- **Border**: 1px solid `rgba(255, 255, 255, 0.1)`.
- **Opacity**: 10-20% for white glass, 5-10% for dark glass.

## 3) Layout System
- **Sidebar**: Fixed on the left (280px). Quiet, high-contrast typography.
- **Main View**: Dashboard-style (scrolling canvas with fixed-width layers).
- **Header**: Sticky glass header with user profile and total value readout.

## 4) Screen Specifications
### [Overview] Dashboard
- **Top Bar**: Total Portfolio Value ($1.2M) + Performance Percentage (+4.2%).
- **Main Deck**: Large Glass Card showing a 30-day performance chart (minimal lines).
- **Secondary Cards**: Recent Insights, Next Appointment, Quick Send.

### [Portfolio] Asset Breakdown
- **Chart Area**: Interactive Donut chart for asset allocation (Equities, Fixed Income, Alts, Cash).
- **Table**: Clean, searchable asset list with editorial typography (Ticker, Name, Value, 24h Change).

### [Insights] Market Analysis
- **Editorial Cards**: Vertical "news" cards with high-quality landscape imagery.
- **Curated Feed**: 3-column grid of investment papers and market summaries.

### [Reports] Secure Documents
- **Categories**: Tax, Portfolio, Transaction, Meetings.
- **Actions**: Download PDF, Share with Advisor.
- **Status**: Visual indicator for "New" documents.

### [Secure Messages] Communication
- **Chat Interface**: Minimalistic layout. Messages appear as subtle glass bubbles.
- **Advisor Card**: Mini-profile of the wealth manager on the right side.

## 5) Component List
1.  **GlassPanel**: Base container with blur and border.
2.  **MagneticButton**: Pill-shaped with custom hover halo.
3.  **EditorialHeading**: Styled Serif text with semantic H1-H4.
4.  **PortfolioChart**: Minimalist, branded line/donut chart.
5.  **AssetTableRow**: Clean data row with highlight on hover.
6.  **InsightsCard**: Content card with image-overlay layout.
7.  **WealthValue**: High-contrast, large-scale number display.
8.  **SecureInput**: Glass-themed text field with focus halo.
