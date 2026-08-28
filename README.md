# gridbot

A robot simulator built in Python. A rectangular grid room holds optional obstacles; a robot occupies one cell and faces a cardinal direction. The user drives the robot with turn and move commands, and the simulator enforces all room rules — the robot cannot walk through walls, obstacles, or off the edge.

---

## Requirements

- Python 3.10+
- `pytest` and `pytest-cov` (dev only)

```bash
pip install -r requirements.txt
```

---

## Usage

### Interactive CLI

```bash
python main.py
```

The REPL boots with a default 8×6 room and a few obstacles. The grid is rendered after every command.

```
+------------------+
| > . . . . . . .  |
| . . . . . # . .  |
| . . # # . . . .  |
| . . . . . # . .  |
| . . . . . . . .  |
| . . . . . . . .  |
+------------------+
Position: (0, 0) | Facing: EAST | Commands executed: 0
```

**Commands:**

| Input | Action |
|---|---|
| `L` | Turn left |
| `R` | Turn right |
| `F` | Move forward one cell |
| `move <seq>` | Execute a sequence, e.g. `move LLRFF` |
| `status` | Redisplay grid and position |
| `reset` | Return robot to initial state |
| `help` | Show command list |
| `quit` / EOF | Exit |

Sequences are parsed **strictly** — any unrecognised character raises an error before any command executes.

### Programmatic API

```python
from gridbot import Room, Simulator, Position, Direction, Command
from gridbot import BoundaryBlockedError, ObstacleBlockedError

room = Room(width=5, height=5, obstacles={Position(2, 2), Position(3, 1)})
sim  = Simulator(room, start_position=Position(0, 0), start_direction=Direction.EAST)

sim.execute(Command.FORWARD)          # move one step
sim.execute_string("LLRFF")           # strict-parse then execute sequence
state = sim.get_state()               # frozen SimulatorState snapshot

print(state.robot.position)           # Position(x=2, y=0)
print(state.robot.direction)          # Direction.EAST
print(state.command_history)          # (FORWARD, LEFT, LEFT, RIGHT, FORWARD, FORWARD)
```

Blocked moves raise instead of silently failing:

```python
try:
    sim.execute(Command.FORWARD)
except BoundaryBlockedError as e:
    print(e.attempted_position)   # the cell the robot tried to enter
except ObstacleBlockedError as e:
    print(e.attempted_position)
```

### Running tests

```bash
pytest --cov=gridbot --cov-report=term-missing
```

136 tests, 100% coverage on the domain layer.

---

## Implementation

### File structure

```
gridbot/
  domain/
    exceptions.py   exception hierarchy
    types.py        Direction, Position, Command (enums + value objects)
    room.py         Room class
    robot.py        Robot class
    simulator.py    Simulator + SimulatorState/RobotState snapshots
  cli/
    display.py      ASCII grid renderer
    repl.py         cmd.Cmd interactive REPL
tests/
  test_direction.py
  test_position.py
  test_room.py
  test_robot.py
  test_simulator.py
  test_cli_display.py
main.py
requirements.txt
```

### Domain model

**`Direction` (Enum)** — `NORTH / EAST / SOUTH / WEST`. Rotation via modular arithmetic on an ordered list; no if/elif chains. Carries `turn_left()`, `turn_right()`, and `delta() → (dx, dy)` using a top-left origin (NORTH = `(0, -1)`).

**`Position` (frozen dataclass)** — `(x, y)` value object. Frozen → hashable → storable directly in `set()` with no key serialisation. Supports `pos + delta` via `__add__`.

**`Command` (Enum)** — `L / R / F`. `from_char()` raises `InvalidCommandError` on any unrecognised character; `from_string()` iterates strictly, failing on the first bad char before any execution begins.

**`Room`** — holds dimensions and a `set[Position]` of obstacles (O(1) lookup). Constructor validates dimensions and obstacle placement. Exposes `is_in_bounds`, `is_obstacle`, `is_passable`. Subclass and override `is_passable()` to add new cell types (doors, traps, teleporters) without touching `Simulator`.

**`Robot` (frozen dataclass)** — immutable value object. `turn_left()`, `turn_right()`, and `_move_to()` each return a **new `Robot` instance**; the original is never modified. Never validates; `Simulator` owns all room rules. `next_position()` computes the cell ahead without producing a new Robot.

**`Simulator`** — orchestrates `Room` and `Robot`. On every `execute()` call, `self._robot` is replaced with the newly constructed `Robot` returned by the turn/move methods — no in-place mutation. `execute()` raises `BoundaryBlockedError` or `ObstacleBlockedError` on a blocked forward move; turns always succeed. `command_history` only contains commands that were actually applied. `get_state()` returns a deep frozen `SimulatorState` snapshot safe to store or compare.

Additional `Simulator` methods:
- `add_obstacle(pos)` — robot-aware obstacle placement: raises `RoomConfigError` if `pos` is the robot's current cell, or if adding the obstacle would leave the robot with no passable in-bounds neighbors. Rolls back atomically on rejection (room is never left in an inconsistent state).
- `reset(pos, direction)` — validates the new position is both passable and not surrounded before accepting it.

### Exception hierarchy

```
GridbotError
├── RoomConfigError          bad dimensions or obstacle placement
├── InvalidPositionError     robot placed out of bounds or on obstacle
├── InvalidCommandError      unrecognised character in command input
└── MoveBlockedError         forward move rejected (carries attempted_position)
    ├── BoundaryBlockedError     would exit the grid
    └── ObstacleBlockedError     would enter an obstacle cell
```

New edge cases get new subclasses — existing hierarchy and callers are never changed.

### Coordinate system

Origin `(0, 0)` is the **top-left** corner. `x` increases right, `y` increases downward.

```
(0,0) → x
  ↓
  y
```

---

## TODOs — production readiness

### Immutable state

`Robot` is already a frozen dataclass — step 1 complete. Remaining steps to make the full design immutable:

- [x] Make `Robot` a frozen dataclass; `Simulator.execute()` constructs a new `Robot` on each state change.
- [ ] `Simulator.execute()` returns a new `Simulator` instance rather than mutating self.
- [ ] Add `Simulator.undo() -> Simulator` (replay all-but-last command from initial state).
- [ ] Remove `reset()` — replay from empty history instead.
- [ ] Update CLI to rebind its `sim` variable on each command (already a one-liner swap).

Public method names and exception types remain unchanged throughout.

### Input / output

- [ ] Accept room configuration from a JSON or YAML file at startup (`python main.py --config room.json`)
- [ ] Support `B` (move backward) as a fourth command
- [ ] Return structured output (JSON) for programmatic callers, not just printed strings
- [ ] Batch mode: `python main.py --commands "LLRFF"` — execute, print final state, exit

### Robustness

- [x] Validate that the start position is not surrounded by obstacles (`Simulator.__init__` and `reset()` raise `InvalidPositionError`)
- [x] Guard `add_obstacle()` against placing on the robot's current cell or fully enclosing the robot (`Simulator.add_obstacle()` with atomic rollback)
- [ ] Add `mypy` to CI and enforce `--strict` type checking throughout

### Testing

- [ ] Integration tests for the CLI REPL using `unittest.mock` to drive `stdin`
- [ ] Property-based tests with `hypothesis` for `Room` and `Simulator` (fuzz edge cases automatically)
- [ ] Benchmark large rooms (e.g. 10 000 × 10 000) to confirm O(1) obstacle lookup holds

### Observability

- [ ] Structured logging (Python `logging` module) at DEBUG level for every command and state transition
- [ ] Expose `Simulator.replay(history)` as a public method for audit / debugging
