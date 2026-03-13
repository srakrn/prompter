# Active Context: Remote Prompter

## Current Work Focus

Multiple scripts feature implemented - users can now create, edit, delete, and select from multiple scripts.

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
- Scroll speed factor computed: `speedFactor = userSpeed × 1000 / max(len(text), 50)`