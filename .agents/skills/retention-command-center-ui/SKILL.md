---
name: retention-command-center-ui
description: Use this skill whenever implementing ChurnShield dashboards, customer risk queues, account workbenches, retraining screens, upload flows, action boards, responsive behavior, loading states, or visual polish. It prevents generic admin UI and preserves the intentional retention command-center design.
---

# Retention Command Center UI

## Visual Direction
ChurnShield should feel like a calm retention command center: warm, focused, evidence-rich, and urgent only where urgency helps. Avoid default SaaS purple gradients and generic white-card dashboards.

## Design Tokens
- Deep ink: `#071A1F`
- Warm canvas: `#F4E9D8`
- Risk ember: `#E85D3F`
- Retention teal: `#2F9C95`
- Caution gold: `#E9B44C`
- Slate text: `#6E7F80`
- Radius: 20px for major panels, 12px for controls.
- Spacing: 4px base, then 8, 12, 16, 24, 32, 48, 64.

## Screen Pattern
1. Start each page with the decision the user needs to make.
2. Put model trust evidence near predictions, not hidden in settings.
3. Pair every risk score with either a driver, a next action, or both.
4. Preserve mobile usefulness by converting dense tables into account cards.
5. Implement loading, empty, and error states for every async screen.

## Motion Pattern
- Use staggered reveals for dashboard panels.
- Animate score bars from 0 to current value on first render.
- Use subtle status transitions for completed actions.
- Avoid constant pulsing except for the critical-risk count.

## Accessibility Requirements
- Use semantic landmarks for nav, main, and page headers.
- Ensure risk colors are backed by labels and icons/text.
- Maintain visible focus states.
- Keep contrast high on warm canvas and deep ink surfaces.

## Common Mistakes To Avoid
- Do not build a plain CRUD table as the main product moment.
- Do not make SHAP/explanation content visually secondary to vanity KPIs.
- Do not show empty charts when there is no dataset; guide the user to upload.
- Do not use animation that makes operational data harder to read.
