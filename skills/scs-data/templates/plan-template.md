# Architecture + Data Plan (Step 0.5)

Fill this in before writing code. User confirms, then code starts.
Scope: 1-3 people, under 6 months, 2D / simple 3D. Engine: Godot 4.x / Unity / Cocos Creator 3.8.x (pick one).

## Game

- One-line brief:
- Engine:
- Win / lose:
- Round length:

## Scene list (6 or fewer)

| Scene / Prefab | Responsibility | Script |
|---|---|---|
| e.g. Player | Move + jump only | `player.gd` / `Player.ts` |
| e.g. Enemy | Patrol + attack only | `enemy.gd` / `Enemy.ts` |
| e.g. HUD | Score + death screen only | `hud.gd` / `Hud.ts` |
| Main | Assemble only, no gameplay logic | `main.gd` / `Main.ts` |

Rule: one scene/prefab = one script, only its own job.

## Signal list

| Signal / Event | Emitted by | Received by |
|---|---|---|
| e.g. `player_died` | Player | HUD, Main |
| e.g. `enemy_killed` | Enemy | Score, Main |

Rule: modules only broadcast. No `get_node` / `find` / `getComponent` / `getChildByName` across modules. If a receiver is deleted, the emitter must still run.

## Data list

Tag every field: type (tuning / content / player) + layer (1-5).

| Field | Type | Layer | Where it lives |
|---|---|---|---|
| e.g. player speed | tuning | 3 — config asset | `config/player.json` / `player.tres` |
| e.g. enemy HP | tuning | 3 — config asset | `config/enemy.json` |
| e.g. patrol range (one enemy) | tuning | 2 — exposed variable | `@export` / `@property` |
| e.g. gravity | tuning | 1 — constant | named `const` |
| e.g. level layout | content | 3 or 4 | config asset / JSON |
| e.g. save progress | player | 5 — player data | JSON save, with `version` |

Layers: 1 constants (`const`), 2 exposed variables (`@export` / `[SerializeField]` / `@property`), 3 config assets (Godot Resource `.tres` / Unity ScriptableObject / Cocos JSON asset), 4 external files (JSON, CSV when thousands of rows), 5 player data (settings apart from saves; save JSON carries a version from day one).

Decide by: how often does it change, how many places use it, developer or player runtime?

## First 5 milestones

1. Playable first:
2.
3.
4.
5.

## One feature at a time

After confirmation, change one module + its config only, then answer: what changed, how to verify it in 30 seconds. Verified → archive → next feature.
