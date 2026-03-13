# Active Context: Remote Prompter

## Current Work Focus

Scroll speed bug fixed — scroll speed is now consistent across scripts of any length.

## Project Status

**IMPLEMENTED** - Multiple scripts feature complete

### New Feature: Multiple Scripts

- **New route:** `/scripts` - Script management UI
- **Script CRUD:** Create, edit, delete scripts via API and UI
- **Script selection:** Dropdown on controller to select active script
- **Storage:** Scripts stored in `scripts.json` file (in-memory persistence)
- **Auto-sync:** Selecting a script broadcasts text to display automatically

### API Endpoints
- `GET /api/scripts` - List all scripts
- `POST /api/scripts` - Create new script
- `GET /api/scripts/<id>` - Get single script
- `PUT /api/scripts/<id>` - Update script
- `DELETE /api/scripts/<id>` - Delete script

### WebSocket Events
- `select_script` - Handle script selection from controller
- `selected_script_update` - Broadcast selected script to all clients

## Scroll Speed Fix

**Bug:** Longer scripts scrolled fewer lines per wheel tick than shorter scripts at the same speed setting.

**Root cause:** The old `speedFactor = userSpeed × 1000 / len(text)` divided by `len(text)` in the multiplier, but `maxScroll_controller` also scales with `len(text)`. This caused `Δscroll% ∝ userSpeed / len(text)²` — a double-normalization by length.

**Fix:** Removed `speedFactor` entirely. The wheel handler now uses:
```js
scrollContainer.scrollTop += deltaY * userSpeed;
```
`maxScroll_controller ∝ len(text)`, so `Δscroll% ∝ 1/len(text)`. On the display, `lines_scrolled = Δ% × totalLines ≈ constant` — independent of text length.

**Removed:** `compute_speed_factor`, `SCROLL_SPEED_BASE_CHARS`, `speedFactor` in `current_state`, `speed_factor_update` socket event, and `speedFactor` JS variable in controller.html.

## Authentication

HTTP basic auth using environment variables:
- `AUTH_USERNAME` and `AUTH_PASSWORD` - both must be set to enable auth
- Auth is disabled when env vars are empty (default behavior)
- Applied to all routes: `/`, `/controller`, `/display`, `/scripts`, `/api/scripts*`

## Design

**Controller (laptop):**
- Script selection dropdown (replaced text input)
- "Manage Scripts" link to `/scripts` page
- Scroll preview area that adapts to text length
- Config controls: font size, color, flip toggles, scroll speed

**Display (phone):**
- Shows flipped/scrolling text from selected script
- Applies CSS transforms for flip effects

## Important Patterns

- Server maintains current state (text, scroll position %, style settings, selectedScriptId)
- New connections receive current state immediately
- Scroll preview uses `min-height: 100%` and `height: auto` to adapt to text content
- When script changes, scroll position resets to top (0%)
- Scroll speed: `scrollTop += deltaY * userSpeed` — fixed pixels per tick, normalizes naturally via `maxScroll ∝ len(text)`, giving constant visible lines per tick on the display
