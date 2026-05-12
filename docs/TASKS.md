# TASKS.md: AURUM CAPITAL PRIVATE BANKING APP

## Phase 1: Architecture & Theme
- [ ] Initialize Next.js 15+ (App Router, Tailwind, TS).
- [ ] Configure `tailwind.config.ts` with "Quiet Luxury" palette (Black, Charcoal, Aurum gold, Silk, Slate).
- [ ] Select and load editorial typography (Google Fonts or localized Serif/Sans combo).
- [ ] Set up global CSS tokens (Spacing, Radii, Glass Shadows, Blur).

## Phase 2: Core Layout
- [ ] Implement `LayoutShell.tsx` (Persistent Glass Header & Sidebar).
- [ ] Build `Navigation.tsx` (with active states for Sidebar).
- [ ] Create `ThemeWrapper.tsx` (with dark/neutral toggle support).

## Phase 3: Component Library (8+ Reusable Items)
- [ ] Component: `GlassPanel.tsx` (Frosted glass container).
- [ ] Component: `MagneticButton.tsx` (Pill-shaped with custom hover halo).
- [ ] Component: `EditorialHeading.tsx` (Styled Serif text).
- [ ] Component: `WealthValue.tsx` (Large, high-contrast number display).
- [ ] Component: `PortfolioChart.tsx` (Minimalist data visualization using Chart.js or Recharts).
- [ ] Component: `AssetTableRow.tsx` (Asset detail row with clean layout).
- [ ] Component: `InsightsCard.tsx` (Grid item for news with image overlays).
- [ ] Component: `SecureInput.tsx` (Glass-themed form input).

## Phase 4: Screen Implementation
- [ ] Page: **Overview (Home)**. Assemble dashboard cards.
- [ ] Page: **Portfolio**. Implement interactive charts and asset tables.
- [ ] Page: **Insights**. Implement the vertical analysis grid.
- [ ] Page: **Reports**. Build the document browser and download UI.
- [ ] Page: **Secure Messages**. Create the minimal chat UI and concierge card.

## Phase 5: Motion & Polish
- [ ] Implement **Cursor Halo** (Glow following the mouse across the dashboard).
- [ ] Add **Page Transitions** (Subtle fades/slides on navigation).
- [ ] Real-time **Wealth Update** animation (Subtle number count-up on load).
- [ ] SEO Optimization (Metadata for luxury banking context).
- [ ] Final accessibility audit (Keyboard Nav, ARIA, 44px targets).

## Phase 6: Validation & Deployment
- [ ] Run `npm run build` and ensure zero errors.
- [ ] Run `npm run lint` and fix all warnings.
- [ ] Validate 404 behavior and mobile responsiveness (390px).
- [ ] Deploy to Vercel and provide the live URL.
