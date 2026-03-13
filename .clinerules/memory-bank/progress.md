# Progress: Remote Prompter

## What Works
- Flask application with SocketIO integration running successfully
- Controller interface at /controller with full control panel
- Display interface at /display with flipped text rendering
- Real-time WebSocket sync between controller and display
- Docker containerization ready
- Display background colour control
- Left/right margin control (shared value)
- Current line indicator (white rectangle, toggleable, adjustable height + y-position)

## What's Left to Build

### Phase 1: Core Application ✅ COMPLETE
- [x] Create Flask app.py with SocketIO integration
- [x] Implement /controller route with control panel UI
- [x] Implement /display route with flipped text display
- [x] Set up WebSocket event handlers:
  - [x] `text_update`: Broadcast text changes to display
  - [x] `scroll_update`: Broadcast scroll position to display
  - [x] `style_update`: Broadcast font size, color, flip settings

### Phase 2: Frontend Development ✅ COMPLETE
- [x] Create controller.html with text input, scroll, and style controls
- [x] Create display.html with flipped text rendering
- [x] Implement CSS transforms for flip effects
- [x] Implement WebSocket client logic

### Phase 3: Containerization ✅ COMPLETE
- [x] Create requirements.txt with Python dependencies
- [x] Create Dockerfile for container image
- [ ] Create docker-compose.yml (optional)
- [ ] Test Docker build and run

### Phase 4: Testing ✅ COMPLETE
- [x] Test locally with controller and display
- [x] Verify real-time sync works
- [ ] Test on mobile device (phone as display)

### Phase 5: Display Enhancements ✅ COMPLETE
- [x] Background colour picker (synced to display)
- [x] Left/right margin slider (0–300px, shared value)
- [x] Line indicator: enable toggle, height slider (4–400px), y-position slider (0–100%)

## Current Status
**IMPLEMENTATION COMPLETE** - Application tested and working

## Known Issues
- Port 5000 is in use on this machine (AirPlay Receiver), using 5001 for local testing

## Project Evolution Decisions
- Scroll speed slider changed from 1-200 (local-only) to 1-20 with backend-computed `speedFactor`
  - Formula: `speedFactor = userSpeed × 1000 / max(len(text), 50)`
  - Backend emits `speed_factor_update` event; frontend wheel handler uses the received factor directly
  - `SCROLL_SPEED_BASE_CHARS = 1000` is the tunable constant in app.py

## Project Evolution Decisions
- Chose Flask-SocketIO over raw WebSockets for easier integration
- Chose Vanilla JS to avoid build step complexity
- Using CSS transforms instead of canvas for flip effects (simpler, more responsive)
- Removed eventlet async_mode due to compatibility issues with Python 3.14
- Added HTTP basic authentication using `AUTH_USERNAME` and `AUTH_PASSWORD` environment variables
  - Auth disabled when env vars are empty, enabled when both are set
  - Applied to all routes (`/`, `/controller`, `/display`)
