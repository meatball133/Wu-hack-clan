# Wu-hack-clan

Autonomous Truck Control System

This project implements a modular system for autonomous truck navigation and control. It consists of three primary modules:

- **Navigation Module**: Manages the planned route (Program) and calculates intermediate path points based on current position and desired destination.
- **Positioning Module**: Fuses GNSS data with IMU (Accelerometer + Gyroscope) and earlier observed points to provide reliable position, acceleration, and heading data, acting as a reality check for sensor inputs.
- **Control Module**: Receives targets from the navigation module, current state from the positioning module, and applies settings (like max speed and steering) to issue updated instructions to the truck via the CAN bus.

## Project Structure

- `src/wu_hack_clan/navigation`: Path programming and pathing logic.
- `src/wu_hack_clan/positioning`: GNSS, IMU, and reality-check fusing.
- `src/wu_hack_clan/control`: Instruction generation targeting the CAN bus.

## Development

This project uses `uv` for dependency management.

```bash
uv sync
```