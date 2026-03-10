# Product Context: Remote Prompter

## Why This Project Exists

This project solves the need for a simple, low-cost teleprompter solution. Professional teleprompter equipment is expensive, while this solution uses a phone as a remote display (with flipped text) and a laptop as the controller.

## Problems It Solves

1. **Cost**: Eliminates need for expensive teleprompter hardware
2. **Simplicity**: Uses devices you already have (laptop + phone)
3. **Flexibility**: Phone can be positioned in various ways (handheld, mounted, etc.)
4. **Mirror Reading**: Text is flipped so the user can read from a beam splitter / mirror setup

## How It Should Work

1. User opens controller URL on laptop
2. User opens display URL on phone
3. Both connect to the same WebSocket server
4. User pastes text on controller → instantly appears on display
5. User scrolls on controller → display scrolls in sync
6. User changes font size/color/flip → display updates in real-time
7. Display shows text in flipped orientation (mirror image) for teleprompter reading

## User Experience Goals

- **Zero configuration**: Both devices auto-connect to same session
- **Instant feedback**: All changes reflect immediately on display
- **Simple controls**: Large, touch-friendly controls on controller
- **Clean display**: Phone display shows only the teleprompter text (no UI clutter)
