# Country Life (いなか暮らし) v3.0.2 — Complete English Translation Patch (Tier 1 + Tier 2)

> ## **⚠️ IMPORTANT: ALWAYS BACK UP YOUR GAME FOLDER BEFORE PATCHING!**
> ## **✅ SUPPORTED GAME VERSION: `いなか暮らし ver3.0.2` (`RJ01650793`) ONLY**

A clean, **non-destructive full English translation patch** for *Inaka Kurashi* / *Country Life* (**いなか暮らし ver3.0.2**, `RJ01650793`, RPG Maker MZ).

> **No game files or copyrighted artwork are included in this repository.**
> You must own a legal copy of the game. This patch modifies your own local game folder and also automatically creates a backup in `_backup_ja/`.

---

## What's Translated

### Tier 1 — UI, Menus, Database & Images
- **Window & System UI**: Title (`Country Life`), currency (`¥`), all 89 system commands/menus/messages, and 10 watched toast-notification variable names
- **Full Database**: All 959 entries across Actors, Classes, Items, Weapons, Armors, Skills, States, Enemies, and Troops
- **Choices & Speakers**: All 252 unique player choices (preserving `[disableIf: ...]` conditions) and 14 speaker names (6,078 occurrences)
- **On-Screen Overlays**: `TextPicture::set` HUD overlays, notifications, and `CustomStatusWindow` age/job labels
- **Custom Plugins & Minigames**: Skill Trees, Fishing, Bug Hunt, Farm Work, Gacha, Shop Bulk Sell, Encyclopedia (`zukan`), Gift Menu (`Present`), New Game+, Skill Usage Limits, Diary/Memories UI labels & tabs, Homework Quiz UI
- **UI Images (43 `.png_` assets)** — decrypted locally, cleanly redrawn in English matching the game's warm brown rounded style, and re-encrypted using your own `System.json` encryption key:
  - `Menu-*` (10 icon buttons: Guide, Items, Load, Quest, Memories, Save, Skills, Skip, Status, Index)
  - `HUI-*` / `UI-*` (Swap, Cum, Slow, Fast, Max, Stop, Solo Action)
  - `danmen-off` / `danmen-on` (`X-Ray OFF` / `X-Ray ON`) & `skill-today` (`Today's Arousal Skills`)
  - Character name & intro banners (`img/pictures/name/*`, 12 images)
  - Trait cards (`tokusei-*`, 5 images)
  - Title logo ribbon (`COUNTRY LIFE`)

### Tier 2 — Full Story, Bubbles, Diary & Quiz
*(Dialogue/bubbles/diary/notifications translated locally on GPU via `entai2965/sugoi-v4-ja-en-ctranslate2`)*
- **Story dialogue (`401`)**: **10,029 occurrences** (8,161 unique lines — **0 Japanese lines remaining**)
- **Speech bubbles (`ZZZ_Fukidashi`)**: **1,342 event bubbles** + plugin message groups (1,471 unique strings), **automatically switched from vertical to horizontal text** (`mgVerticalText: "false"`)
- **Diary / Memories (`ZZZ_DiaryAchievement`)**: 146 unique entry titles & descriptions
- **Random notifications (`ZZZ_RandomNotifyMessage`)**: 91 unique messages
- **Homework Quiz (`ZZZ_HomeworkQuiz.js`)**: All **100 trivia questions**

---

## Requirements

- **Python 3.10+**
- **Pillow** (only needed for redrawing UI images):
  ```bash
  pip install pillow
  ```

---

## How to Install

### Windows (One-Click)
1. Download or clone this repository.
2. Double-click **`apply_patch.bat`**.
3. Drag and drop your `いなか暮らしver3.0.2` game folder (the folder containing `Game.exe`) into the window and press Enter.

### Command Line
```bash
python apply_patch.py "/path/to/いなか暮らしver3.0.2"
```

To skip redrawing UI images:
```bash
python apply_patch.py "/path/to/いなか暮らしver3.0.2" --skip-images
```

---

## How to Uninstall / Revert to Japanese

Double-click **`restore_backup.bat`**, or run:
```bash
python apply_patch.py "/path/to/いなか暮らしver3.0.2" --restore
```

---

## Contributing

Translations live in plain JSON dictionaries under [`translations/`](translations/):
- `system.json`, `database.json`, `speakers.json`, `choices.json`, `overlays.json`, `plugins.json`, `plugin_js.json` (Tier 1)
- `dialogue.json`, `bubbles.json`, `diary.json`, `random_notify.json`, `quiz_qa.json` (Tier 2)

Feel free to open a pull request to refine phrasing or polish any lines!
