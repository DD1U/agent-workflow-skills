---
name: scs-data
description: Fix a game's architecture and data plan before writing code — SCS (Scene / Config / Signal) + 3 data types in 5 layers. Use when starting a new game, adding a feature, tuning numbers, refactoring, or fixing a bug in Godot 4.x, Unity, or Cocos Creator 3.8.x. New game / new feature: scene list, signal list, data list and first 5 milestones for user confirmation, then code one feature at a time. Tune numbers / small fix: light path, name only the affected row or module, no full plan. Scope: 1-3 people, under 6 months, 2D and simple 3D, platformer / roguelike and similar; no MMO, big world, or strong networking. UE not in v1.
---

# SCS + Data Separation

Write code only after the plan is fixed. For a new game / new feature, the plan is three lists plus the first 5 milestones. For tuning numbers or a small fix, the plan is the light path in Step 1 — name only the affected row or module. No code in the plan step.

Source: 野路子游戏车间, "AI开发游戏时使用的游戏架构" (SCS) and "用AI做游戏，为什么数据分离很重要" (data 3 types in 5 layers). This skill is the standalone form of step 0.5 of game-workflow — use it on its own for any Godot / Unity / Cocos feature, not only for whole new games from game-workflow.

## Q0 — Ask the engine first

If the user has not stated an engine, ask before anything else. The mapping below depends on it — Godot's `signal` and Cocos' EventBus are two different implementations.

- Ask one question: which engine? Options: Godot 4.x / Unity / Cocos Creator 3.8.x / 还没定，帮我选. Every option also allows free text.
- Presentation: show options and the text input together in one card/widget, same as game-workflow step 0. Do not use an options-only widget — it has buttons but no input box, so the user loses the free-text path. Put the input inside the options area itself, as an "其他，自己写…" option row, not as a separate field below the options.
- If they pick "还没定，帮我选", ask one follow-up: target platform? Then recommend and say so: WeChat Mini Game → Cocos Creator 3.8.x; Web / PC → Godot 4.x; 3D / console / team already on Unity → Unity. Always give feedback when defaulting, e.g. "你选了还没定，我帮你定为 Cocos，因为你要做微信小游戏". Never jump silently to the plan.
- If they pick an engine, use it for the whole task. If they want to change engine mid-way, say so up front: the scene / signal / data lists can stay, but the mapping, the code, the scene / prefab files, the config assets, the save code and the build / export all have to be redone, and any repo found for the old engine has to be found again.
- Order note: standalone, Q0 runs first. Inside game-workflow, Q0 runs at step 0.5, after the brief is grilled in step 0 — the brief itself is engine-agnostic, so this is not a contradiction.

## Scope (fixed in v1, do not expand)

- Engines: Godot 4.x first, Unity second, Cocos Creator 3.8.x full mapping (user's main engine). UE not in v1.
- Scale: 1-3 people, under 6 months. The whole architecture must fit in one person's head: scenes 6 or fewer, signal list fits on one page, config one person can maintain.
- Types: 2D and simple 3D, platformer, roguelike and similar. No MMO, big world, or strong networking.
- Use: AI-assisted development. New game / new feature: produce the structure and data lists first, user confirms, then write code. Tune numbers / small fix: light path in Step 1, no full plan.
- If the user already has a Godot / Unity / Cocos project, apply this skill to the new feature only. Do not rebuild the whole project to SCS in one go.

## Step 1 — Output the plan, stop for confirmation

Branch by task size first. Do not force a full plan on a small task.

- New game / new feature — full plan: do not write code in this step. Output the three lists plus the first 5 milestones, then stop for user confirmation.
  - Scene list (6 or fewer): name + responsibility. One scene / prefab = one script, only its own job; the main scene only assembles.
  - Signal list: who emits what, who receives it. One signal, one emitter, one meaning; use past-tense event names, e.g. `player_died`, `enemy_killed`.
  - Data list: every number / field the game needs, tagged by type and layer (below).
  - First 5 milestones: playable first, richer later.
- Tune numbers — light path, no full plan: name only the data row that changes, change it in its config / exposed variable, then 30-second verify. Do not re-output the three lists.
- Small bug fix — light path, no full plan: name only the affected module (and its signal, if one is involved), fix it, then 30-second verify. Do not re-output the three lists.
- Refactor an existing module to SCS — one module at a time, not the whole project. Name the module, its config and its signals, then do that module only.

Blank template: `templates/plan-template.md` in this skill's own folder (`skills/scs-data/templates/` in the repo). A filled example is at the end of this file — copy its shape, not its numbers.

## SCS — three hard rules

- Scene: one scene / prefab = one script, only its own job. Main scene only assembles (instantiates prefabs / scenes), no gameplay logic.
- Config: numbers never live in logic. Put them in config or an exposed variable. Split config by player / enemy / level — never one giant `game_config` for everything.
- Signal: modules only broadcast, never directly reference another module. No `get_node` / `find` / `getComponent` / `getChildByName` across modules. If a module is deleted (e.g. the whole HUD), the emitter must still run.
  - Exception, do not over-flag: reaching a module's own children inside its own scene is allowed (e.g. Player reading its own sprite). The ban is on reaching another module. `arch_check.py` flags these as "check manually", not as proven violations — see the Check section.

## Data — 3 types, 5 layers

First two types are developer static config; the third is player runtime state.

- Types: tuning data (speed, damage, drop rate — changes most often); content data (levels, item names / descriptions / icon refs — mostly fixed, but many rows); player data (progress, save, settings — one copy per player, produced at runtime).
- Layers — decide by three questions: how often does it change, how many places use it, developer or player runtime?
  1. Constants: never changes, used in one place only. Named `const`, e.g. gravity, max inventory slots. No anonymous magic numbers in logic.
  2. Exposed variables: changes, but only on one node. Godot `@export`, Unity `[SerializeField]`, Cocos `@property` — shown in the Inspector, saved in the scene / prefab, not in code.
  3. Config assets: global, reused in many places (item table, skill table, balance table). Godot custom Resource saved as `.tres`, Unity ScriptableObject saved as `.asset`, Cocos JSON asset loaded with `resources.load`. One change updates everywhere; text format, Git-friendly diffs. Pitfall: a shared asset is one shared instance — editing one enemy's HP changes all enemies using it. Fix by `Duplicate` / Make Unique / `local_to_scene`, or `instantiate` a copy per use in Cocos.
  4. External files: data that must leave the project for external tools or the community. JSON (safe, readable, never executes code); CSV / Excel only when rows reach the thousands or a dedicated numbers person exists. Do not use `.tres` for untrusted shared content — it can embed scripts.
  5. Player data: settings and saves, kept apart. Settings: Godot `ConfigFile` + `UserDir`, Unity `PlayerPrefs`, Cocos `sys.localStorage` / WeChat `wx.setStorageSync` — settings only, never progress. Saves: JSON file, Godot to `UserDir` with `FileAccess`, Unity `JsonUtility` to `PersistentDataPath`, Cocos / WeChat JSON to storage. Saves carry a version number from day one; on load, if the version is older, run migration before using it.
- Do not separate every number. Prototype with hardcoded numbers first if the gameplay is unproven; extract to config once the numbers stabilise. Do not make 40 tunable parameters when 10 key ones will do.

## Engine mapping (full depth for all three; UE is out of v1)

- Godot 4.x: scene `.tscn`, `signal`, config Autoload + `@export`, config asset Resource `.tres`, save `ConfigFile` + JSON in `UserDir`.
- Unity: Prefab, ScriptableObject `.asset`, `[SerializeField]`, C# `event` / `UnityEvent`, save `PlayerPrefs` + JSON in `PersistentDataPath`. ScriptableObject edits in the editor save, but runtime edits do not persist after restart — static config only, never a save.
- Cocos Creator 3.8.x (TypeScript, user's main engine): Prefab `.prefab` + one Component `.ts` per prefab, main scene only instantiates prefabs; config JSON assets (`JsonAsset`, `resources.load`), split by player / enemy / level; exposed variables with `@property`; signals via a single EventBus singleton built on `EventTarget` from `'cc'` — Cocos has no built-in global signal, so define the bus and the event list first (reuse the project's existing bus if it has one), modules only `emit` / `on`, never `find` / `getComponent` / `getChildByName` across modules; player data via `sys.localStorage` and, in WeChat Mini Game, `wx.setStorageSync` / `wx.getStorageSync`, save JSON carries a `version` field. Cocos pitfalls: a shared Prefab / asset is one shared instance — `instantiate` a copy per use before mutating; resources load async — do not start play until config has loaded.

## Copy-paste code — do not reinvent these each time

### Cocos EventBus singleton (TypeScript, 3.8.x)

```ts
// EventBus.ts — one singleton, defined before any module uses it.
// Use the EventTarget from 'cc', not the browser's global EventTarget / CustomEvent
// (those may not exist in WeChat Mini Game). If the project already has an
// EventBus, reuse it — do not create a second one.
// Modules only emit / on. Never find / getComponent / getChildByName across modules.
import { EventTarget } from 'cc';

export const GameEvents = {
  PLAYER_DIED: 'player_died',
  ENEMY_KILLED: 'enemy_killed',
  SCORE_CHANGED: 'score_changed',
} as const;
export type GameEventName = (typeof GameEvents)[keyof typeof GameEvents];

export const eventBus = new EventTarget();
```

Usage — emitter: `eventBus.emit(GameEvents.PLAYER_DIED)`. Receiver, in a Component: `eventBus.on(GameEvents.PLAYER_DIED, this.onPlayerDied, this)` in `onEnable`, and `eventBus.off(GameEvents.PLAYER_DIED, this.onPlayerDied, this)` in `onDisable`. `emit` takes at most 5 extra args, passed after the event name.

### Godot signal (GDScript, 4.x)

```gdscript
# player.gd — emits only, never touches HUD directly.
class_name Player
extends CharacterBody2D
signal player_died
func die() -> void:
    player_died.emit()

# hud.gd — receives only. Drag the Player node onto this export in the Inspector.
@export var player: Player
func _ready() -> void:
    player.player_died.connect(_on_player_died)
func _on_player_died() -> void:
    show_death_screen()
```

### Unity event (C#)

```csharp
// Player.cs — emits only.
public event System.Action OnPlayerDied;
void Die() { OnPlayerDied?.Invoke(); }

// Hud.cs — receives only. Drag the Player object onto this field in the Inspector.
[SerializeField] private Player player;
void Start() { if (player != null) player.OnPlayerDied += ShowDeathScreen; }
void OnDestroy() { if (player != null) player.OnPlayerDied -= ShowDeathScreen; }
```

### Save with version + migration (Cocos, TypeScript)

```ts
// save.ts — version from day one. Old save migrates before use, never crashes on load.
import { sys } from 'cc';

export interface SaveData { version: number; bestScore: number; level: number; }
const SAVE_KEY = 'game_save_v1';
const CURRENT_VERSION = 1;

export function loadSave(): SaveData {
  const raw = sys.localStorage.getItem(SAVE_KEY);
  if (!raw) return { version: CURRENT_VERSION, bestScore: 0, level: 1 };
  const data = JSON.parse(raw) as SaveData;
  if (data.version === 1) return data;
  // v0 -> v1 migration: old save had no level field.
  return { version: CURRENT_VERSION, bestScore: data.bestScore ?? 0, level: 1 };
}
export function storeSave(data: SaveData) {
  sys.localStorage.setItem(SAVE_KEY, JSON.stringify({ ...data, version: CURRENT_VERSION }));
}
```

In WeChat Mini Game replace `sys.localStorage` with `wx.setStorageSync(SAVE_KEY, JSON.stringify(...))` / `wx.getStorageSync(SAVE_KEY)`. Settings use a separate key — never mix settings and progress in one save.

### Save with version (Godot, GDScript)

```gdscript
# save.gd — JSON in UserDir, version from day one.
const SAVE_PATH := "user://save.json"
const CURRENT_VERSION := 1
func load_save() -> Dictionary:
    if not FileAccess.file_exists(SAVE_PATH):
        return {"version": CURRENT_VERSION, "best_score": 0, "level": 1}
    var parsed = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
    if not (parsed is Dictionary):
        return {"version": CURRENT_VERSION, "best_score": 0, "level": 1}
    var data: Dictionary = parsed as Dictionary
    if data.get("version", 0) == 1:
        return data
    return {"version": CURRENT_VERSION, "best_score": data.get("best_score", 0), "level": 1}
func store_save(data: Dictionary) -> void:
    data["version"] = CURRENT_VERSION
    FileAccess.open(SAVE_PATH, FileAccess.WRITE).store_string(JSON.stringify(data))
```

## Step 2 — One feature at a time after confirmation

Change only one feature — its emitter + its receivers + its config — then answer what changed and how to verify it in 30 seconds. Verified → archive (commit / save) → next feature. One signal feature touches two modules by definition (e.g. Spike emits, HUD receives); that is one feature, not two. Do not split an emitter from its receivers across steps.

## Check — `arch_check.py`

Run it from the repo root as `python3 skills/scs-data/scripts/arch_check.py --dir <game-dir>`, or `cd skills/scs-data && python3 scripts/arch_check.py --dir <game-dir>`. The same script also lives at `scripts/arch_check.py` in the game-workflow repo — the two copies must stay identical; edit the repo copy first, then copy it over. Run it after the first feature is written and after each feature after that — not after the plan is confirmed, because there is no code to check yet. It reports warnings only, never blocks.

- It checks: possible cross-module direct references, anonymous numbers in logic files, a single giant config file (one config file over 80 lines), a save with no version field, and scene / prefab count over 6 (scenes are `.tscn` / `.unity` / `.fire`, prefabs are `.prefab` — both count).
- What it cannot do (read this before trusting it): it cannot tell whether a `get_node` reaches another module or the module's own child — it flags it as "check manually". It does not check whether a signal list file exists, or whether the plan's lists match the code. It is a reminder, not acceptance. The plan lists and the 30-second verification are the acceptance.
- Fix what it flags, or state why not.

## Filled example — platformer, player touches a spike and dies

Game: one-line brief — 2D platformer, jump across platforms, avoid spikes, collect pickups, reach the flag to win. Engine: Cocos Creator 3.8.x. Win: reach the flag. Lose: touch a spike, or fall out of the level. Round: one level, about 60 seconds.

How this example is written — copy these three rules, not just the tables:
- One signal, one emitter. If two modules could emit the same event, pick the one that detects it and write only that one. `player_died` is detected by Spike, so only Spike emits it.
- Every data row is a real field in the game. No placeholder rows. If a field does not exist (a static spike has no patrol range), do not invent a row for it — leave it out.
- Every scene has one job, stated in one line. If a scene needs two jobs, split it.

### Scene list (6)

| Scene / Prefab | Responsibility | Script |
|---|---|---|
| Player | Move + jump only | `Player.ts` |
| Spike | Detect touch only, emit `player_died` | `Spike.ts` |
| Flag | Detect reach only, emit `level_cleared` | `Flag.ts` |
| Pickup | Detect collect only, emit `score_changed` | `Pickup.ts` |
| HUD | Score + death / win screen only | `Hud.ts` |
| Main | Assemble only, no gameplay logic | `Main.ts` |

### Signal list

| Signal / Event | Emitted by | Received by |
|---|---|---|
| `player_died` | Spike | Player, HUD, Main |
| `level_cleared` | Flag | HUD, Main |
| `score_changed` | Pickup | HUD, Main |

### Data list

| Field | Type | Layer | Where it lives |
|---|---|---|---|
| player speed | tuning | 3 — config asset | `config/player.json` |
| jump force | tuning | 3 — config asset | `config/player.json` |
| spike damage | tuning | 3 — config asset | `config/enemy.json` |
| pickup value (one pickup is worth 10, another is worth 50) | tuning | 2 — exposed variable | `@property` on Pickup |
| gravity | tuning | 1 — constant | named `const` in `Player.ts` |
| level layout | content | 3 — config asset | `config/level1.json`, `config/level2.json` |
| best score / level reached | player | 5 — player data | JSON save, with `version` |

### First 5 milestones

1. Player moves and jumps on one platform, 30-second check: arrow keys move, space jumps.
2. Spike kills the player, death screen shows, 30-second check: touch spike → Spike emits `player_died` → HUD shows death.
3. Flag clears the level, win screen shows.
4. Pickup adds score, save stores best score with version.
5. Second level loads from `config/level2.json`, no code change.

## Rules

- No hardcoded numbers in logic except named `const`; no direct cross-module references (`get_node` / `find` / `getComponent` / `getChildByName` across modules); no single giant config file; no save without a version field. `arch_check.py` reports these as warnings — fix them or state why not.
- Do not write code before the user confirms the plan: for a new game / new feature, the three lists and the first 5 milestones; for tuning numbers / a small fix, the affected row or module named in Step 1.
- One feature at a time (one feature = its emitter + its receivers + its config). Do not rebuild an existing project to SCS in one go.
