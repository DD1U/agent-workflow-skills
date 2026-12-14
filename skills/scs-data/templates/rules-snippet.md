# Game rules — paste into AGENTS.md / project rules (Step 0.5)

Scope: 1-3 people, under 6 months, 2D / simple 3D. Godot 4.x / Unity / Cocos Creator 3.8.x.

## Hard rules

- One scene / prefab = one script, only its own job. Main scene only assembles.
- Numbers never live in logic. Put them in config or an exposed variable (`@export` / `[SerializeField]` / `@property`). Split config by player / enemy / level — never one giant config file.
- Modules only broadcast signals/events. Never reference another module directly: no `get_node` / `find` / `getComponent` / `getChildByName` across modules.
- Cocos: signals go through one EventBus singleton (`EventTarget`). Define the bus and the event list first. Prefabs are shared instances — `instantiate` a copy per use before mutating. Resources load async — do not start play until config has loaded.
- Saves carry a version number from day one. On load, migrate older versions before using them. Settings and saves are kept apart.
- No anonymous magic numbers in logic (except named `const`, 0 / 1 / -1). Prototype with hardcoded numbers only until the gameplay is proven, then extract to config.

## Workflow

- Before code: new game / new feature — output scene list (6 or fewer), signal list, data list, first 5 milestones. User confirms, then code starts. Tune numbers / small fix — light path: name only the affected row or module, no full plan.
- One feature at a time: change one feature only — its emitter + its receivers + its config — say what changed and how to verify it in 30 seconds. Verified → archive → next feature.
- Run `arch_check.py` after the first feature is written and after each feature after that. It reports warnings only — fix what it flags, or state why not.
