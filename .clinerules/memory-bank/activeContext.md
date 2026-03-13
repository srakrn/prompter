# Active Context: Remote Prompter

## Current Work Focus

This is a new project in the planning phase. Technology stack has been decided:

- **Backend:** Python with Flask + Flask-SocketIO
- **Frontend:** Vanilla HTML/CSS/JavaScript
- **Real-time:** WebSockets (via Flask-SocketIO)
- **Container:** Docker, exposed on port 5000

## Project Status

**NOT YET STARTED** - Waiting for implementation phase.

### Decisions Made
1. Backend: Python Flask + Flask-SocketIO for WebSockets
2. Frontend: Vanilla HTML/CSS/JS (lightweight, no build step)
3. Real-time communication: WebSockets for instant sync
4. Docker port: 5000

## Authentication (added)

HTTP basic auth added using environment variables:
- `AUTH_USERNAME` and `AUTH_PASSWORD` - both must be set to enable auth
- Auth is disabled when env vars are empty (default behavior)
- Applied to all routes: `/`, `/controller`, `/display`

## Updated Design (per user request)

**Controller (laptop):**
- Text input area to paste/type text → sends to phone
- Config controls: font size slider, color picker, flip toggles
- Scroll control: slider to control scroll position on phone
- Does NOT display scrolling text - just controls

**Display (phone):**
- Shows flipped/scrolling text
- Applies CSS transforms for flip effects

## Next Steps

1. Create Flask application with WebSocket support
2. Implement `/controller` route with control panel (no text preview)
3. Implement `/display` route with flipped text rendering
4. Set up WebSocket events for state sync:
   - `text_update`: Broadcast text changes
   - `scroll_update`: Broadcast scroll position (0-100%)
   - `style_update`: Broadcast font size, color, flip settings
5. Create Dockerfile and docker-compose.yml
6. Test locally with both interfaces

## Important Patterns

- Server maintains current state (text, scroll position %, style settings)
- New display connections receive current state immediately
- Controller broadcasts all changes to server
- Server broadcasts to all display clients
- Display uses `white-space: pre-wrap` for consistent line breaks
- Scroll sync uses percentage (0-100%) for resolution independence
- Scroll speed is user-facing 1-20; backend computes actual `speedFactor = userSpeed × 1000 / max(len(text), 50)` so the slider is consistent regardless of text length — long texts automatically get a smaller factor, short texts get a larger one
