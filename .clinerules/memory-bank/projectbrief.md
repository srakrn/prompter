# Project Brief: Remote Prompter (Teleprompter App)

## Core Requirements

A teleprompter application with two interfaces:
1. **Controller Interface** (laptop): Full control panel for managing text
2. **Display Interface** (phone/remote): Flipped text display that mirrors controller

### Functional Requirements

1. **Text Management**
   - Paste text into controller
   - Text syncs to display in real-time

2. **Display Customization**
   - Adjust font size
   - Adjust font colour
   - Horizontal flip (mirror)
   - Vertical flip (upside-down)

3. **Scrolling**
   - Scroll through text on controller
   - Display mirrors scroll position (synchronized)

4. **Display Synchronization**
   - Controller and display states match (except for flip transformations)
   - Real-time updates via WebSockets

### Technical Requirements
- Hosted locally in Docker container
- Exposed on port 5000
- Two separate URLs: `/controller` and `/display`
