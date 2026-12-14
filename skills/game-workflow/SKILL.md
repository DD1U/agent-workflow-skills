---
name: game-workflow
description: Make a small playable game by first grilling a vague brief into clear gameplay and rules, then fixing the architecture and data plan with the scs-data skill (SCS + 3 data types in 5 layers), then finding a finished, clearly-licensed GitHub repo that matches, adapting it, auto-playtesting it, and exporting it for Web / WeChat Mini Game. Use when the user wants a game prototype, wants to reuse an existing game repo, or asks for auto-playtest, single-file export, or WeChat export. Scope: Godot 4.x first, Unity second, Cocos Creator 3.8.x full mapping (user's main engine), UE not in v1; 1-3 people, under 6 months, 2D and simple 3D, platformer / roguelike, no MMO, big world, or strong networking. Do not use for a from-scratch engine game or for a Cocos Creator project that is already in progress.
---

# Game Workflow

One sentence, one playable game — by reusing a finished repo, not by inventing a template. If the one sentence is vague, grill it first (step 0) — a clear brief saves the rework later. Then fix the architecture and data plan before writing code (step 0.5): SCS for structure, 3 data types in 5 layers for data.

## Core workflow

0. **Grill the brief first — only when the one-liner is vague**
   - Skip this step entirely when the user already stated the gameplay and the win/lose rules clearly. Only ask about what is actually missing.
   - Ask at most 5 questions in one round, and only about gameplay and rules. Never ask about art style here — style is decided later, when swapping art.
   - Q1 is the fork — ask it first: What is the core action? (match-3 / collect-and-dodge / card battle / tower defense / shooter). The follow-ups depend on the answer. Never ask the same generic follow-ups for every type.
   - Then ask at most 4 follow-ups, only the missing ones, chosen by type:
     - match-3 消消乐: 消除规则是什么 (三消 / 四消出特殊块 / 连锁加分)? 胜负是限时得分、步数达标还是通关? 一局多长，有没有关卡?
     - collect-and-dodge 收集躲避: 收集什么、躲什么? 速度和命数怎么定? 难度怎么涨? 怎么算赢、怎么算输?
     - card battle 卡牌: 牌怎么来、费用怎么算? 一回合出几张? 对手是 AI 还是人? 胜负是扣血还是比分数?
     - tower defense 塔防: 地图路线是固定还是自选? 塔有几种、资源怎么来? 波次怎么涨? 漏几只怪算输?
     - shooter 射击: 武器和瞄准方式? 敌人种类和出现节奏? 是过关还是无尽模式? 怎么算赢、怎么算输?
     - Other / free-text type: fall back to generic — 一局里核心循环是什么? 怎么算赢、怎么算输? 一局多长，有没有升级和关卡?
   - If the user picks "随便，你定" for Q1, use match-3 as the sensible default and ask its follow-ups — never re-ask Q1. Always give feedback when defaulting: say what you picked for them, e.g. "你选了随便，你定，我帮你定为消消乐", and show it in the summary as "消消乐（你让我定的）". Never jump silently to the next questions without that feedback. Same for any other question: if they pick "随便，你定", state the default you used.
   - Give options for every question, so the user can recognise what they want instead of having to describe it. Example options for core action: match-3 / collect-and-dodge / card battle / tower defense.
   - Every question must also offer a "随便，你定" (you decide) option. If the user picks it, use the sensible default and move on — never get stuck at the question step.
   - Always allow free-text as well: alongside the options, give the user a text input and tell them they can type their own answer instead of picking. Options are a shortcut for recognition, never a restriction. If they type something like "像切水果那种爽感", use their words as the answer.
   - Presentation: show options and the text input together in one card/widget. Do not use an options-only widget — it has buttons but no input box, so the user loses the free-text path. Put the input inside the options area itself, as an "其他，自己写…" option row, not as a separate field below the options.
   - One round only. Once answered, summarise the brief in one short paragraph (gameplay + win/lose + round length) and start step 0.5. Do not re-ask.

0.5. **Fix the architecture and data plan before writing code — use the scs-data skill**
   - This step is now the standalone `scs-data` skill (`skills/scs-data/SKILL.md`). Invoke it here: it asks the engine (Q0 — Godot 4.x / Unity / Cocos Creator 3.8.x, or "还没定，帮我选"; in this workflow Q0 runs here at step 0.5, after the brief is grilled — standalone it runs first), then outputs the scene list (6 or fewer), signal list, data list and first 5 milestones, stops for user confirmation, and writes code one feature at a time. Tune numbers / small fixes use its light path, not the full plan.
   - Do not duplicate its rules here. The full SCS three hard rules, data 3 types in 5 layers, full engine mapping, copy-paste EventBus / signal / save code, and the filled platformer example live in `scs-data`.
   - Run `scripts/arch_check.py --dir <game-dir>` (also at `skills/scs-data/scripts/arch_check.py`) after the first feature is written and after each feature after that — not after the plan is confirmed, because there is no code to check yet. Warnings only, never blocks — `get_node` hits are "check manually" (own-child access is allowed), and it also warns on scene count over 6.

1. **Find a repo, don't invent a game**
   - Ask the user for the gameplay in one sentence, e.g. "match-3", "tower defense", "card battle".
   - Run `scripts/find_repo.py --gameplay "<gameplay>" --limit 10`.
   - It searches GitHub for repos with that gameplay, HTML5 / Canvas / Three.js / Cocos, and filters to a clear open-source license.
   - Pick only from the returned list. Never pick a repo with no license, GPL/AGPL, or unknown assets.
   - Judge each candidate against step 0.5 as well: does it hardcode numbers everywhere, does it reference across modules, does it have one giant file? Report the refactor cost. Prefer a repo that is already close to SCS; a playable but messy repo is usable only if the refactor cost is stated up front.

2. **Check the license before touching code**
   - Run `scripts/license_check.py <owner/repo>`.
   - Allowed: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, CC0.
   - Blocked: no license, GPL, AGPL, LGPL, proprietary, "for learning only".
   - Also check: README says the game is complete and playable, last commit is not ancient, and art/music are original or clearly licensed. If art is ripped IP (Mario, Pokemon, etc.), stop and tell the user.

3. **Clone and adapt, don't rewrite**
   - Clone to a work directory, create a git branch `adapt/<game-name>`.
   - Read README, entry file (`index.html` / `game.js` / `main.ts`), and the game loop first.
   - Change only what the user named: title, characters, rules, difficulty, language.
   - Adapt to the step 0.5 plan as you go: move numbers out of logic into config, replace direct cross-module references with signals/events, one feature at a time.
   - Keep the game's own structure. Do not convert HTML5 to Cocos or Cocos to HTML5 in this step — that is a separate porting job.

4. **Make it testable (the two hooks)**
   - Add, or keep if already present:
     - `window.__gameState()` → `{ phase: "title"|"playing"|"won"|"lost", score, hearts, fps, hero: {x,y}, pickups: [{x,y}], enemies: [{x,y}], world: {w,h} }`
     - `window.__autoplay(state)` → for non-arrow-key games, one sensible move per call, about 10 calls per second. Examples: match-3 swaps two tiles, card game plays the first playable card, tower defense places the cheapest tower.
   - These hooks are only for testing. Players never trigger them.

5. **Build a single file for preview**
   - Run `scripts/build_html.py --dir <game-dir> --out dist/index.html`.
   - It inlines JS/CSS and local assets as base64, adds a no-network CSP, and caps at 24MB.
   - This is for preview and sharing, not for the final multi-platform build.

6. **Auto-playtest — script test, not real-device test**
   - Run `scripts/playtest.py --url dist/index.html --seconds 30`.
   - It opens headless Chrome, starts the game, calls `__autoplay` / arrow keys, and reports: phases reached, best score, hearts left, fps min/avg, console errors, network requests, screenshots.
   - Pass = reaches won or lost, zero console errors, fps stays above the threshold the user set.
   - Fail = stuck on title, error, or fps collapse. Fix code, rebuild, retest.
   - This does NOT test fun, touch feel, heat, or real-phone performance. Those need a real device.

7. **Export**
   - Web: the single HTML from step 5 is the deliverable.
   - WeChat Mini Game: run `scripts/wechat_check.py --dir <game-dir>`.
     - Checks: under 4.00MB, single canvas / single WebGL, no DOM overlays, top UI below the capsule safe area (topHudY, usually 88px), no forced interstitial ads.
     - If it fails, fix the listed item and re-check. Do not ship a failing build.
   - Multi-platform (iOS / Android / more): port to Cocos Creator and build there. This plugin does not replace Cocos.

## Rules

- Never present a repo as verified until `license_check.py` passes.
- Never copy art/music from a repo whose assets are not clearly licensed.
- Never claim a playtest proves a game is fun. It only proves it can be played.
- If the user already has a Cocos project, do not rebuild it in HTML5. Use this workflow for new prototypes only.
- Step 0.5 scope is fixed in v1: Godot 4.x first, Unity second, Cocos Creator 3.8.x full mapping; UE not in v1. 1-3 people, under 6 months, 2D and simple 3D only; no MMO, big world, or strong networking.
- Hard bans in step 0.5: no hardcoded numbers in logic except named `const`; no direct cross-module references (`get_node` / `find` / `getComponent` / `getChildByName`); no single giant config file; no save without a version field. `arch_check.py` reports these as warnings — fix them or state why not.
