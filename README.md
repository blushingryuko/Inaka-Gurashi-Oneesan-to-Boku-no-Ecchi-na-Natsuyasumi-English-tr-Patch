# Country Life: My Naughty Summer Vacation with My Older Sister — English Patch

> ## **⚠️ IMPORTANT: ALWAYS BACK UP YOUR GAME FOLDER BEFORE INSTALLING!**
> ## **✅ SUPPORTED VERSION: `いなか暮らし ver3.0.2` (`RJ01650793`) ONLY**
> **🔞 Adult (18+) Game Patch** — Contains no game files or copyrighted artwork. You must own a legal copy of the game.

---

## Game Information

| Field | Details |
|---|---|
| **English Title** | *Inaka Gurashi Onesan to Boku no Echi na Natsu Yasumi* / *Country Life: My Naughty Summer Vacation with My Older Sister* |
| **Original Title** | 田舎ぐらし おねえさんとボクのエッチな夏休み |
| **Official Language** | Japanese |
| **Developer** | Pakopan (ぱこぱん) |
| **Release Date** | 2026-07-25 (latest) |
| **Product ID** | [`RJ01650793`](https://www.dlsite.com/maniax/work/=/product_id/RJ01650793.html) |
| **Patched Version** | `いなか暮らし ver3.0.2` (RPG Maker MZ) |

---

## What's Translated

- **Full UI & Menus** — Window title (`Country Life`), currency (`¥`), commands, save/load/options, status screens, and toast notifications
- **Items, Skills & Database** — All 959 entries (actors, classes, items, weapons, armors, skills, states, enemies, troops)
- **All Dialogue & Choices** — Over 10,000 story dialogue lines, all 252 unique choices (with game conditions preserved), and all character speaker names
- **Speech Bubbles** — Event & plugin speech bubbles, automatically switched to **horizontal** English text
- **Diary / Memories & Random Notifications** — Entry titles, descriptions, and popup messages
- **Minigames & Plugins** — Skill Trees, Fishing, Bug Hunt, Farm Work, Gacha, Shop Bulk Sell, Index (`zukan`), Gift Menu, New Game+, Skill Usage Limits, and all **100 Homework Quiz** questions
- **UI Images (67 assets)** — Menu buttons, scene controls, `X-Ray ON/OFF`, character name & intro banners, trait cards, all **11 map area icons** (`Bath`, `Toilet`, `Living Rm`, `Kitchen`, `Hall`, `Candy Shop`, etc.), all **7 Shrine Worship images** (`Clap`, `Pray`, `Bow`, `Success!`, `Fail!`, `Time Up!`, title), **6 time-of-day speech bubbles**, and a `COUNTRY LIFE` ribbon on the title screen (redrawn locally on your own game files)

### Not Translated Yet
- **Tutorial screenshot guides** (`ss/game/ss-hatake-*`, `ss-fish-*`, `ss-bug-*`, `ss-hw-*` — full-screen captures of the original Japanese minigame UI; the actual live minigames are translated!)
- A few **video GIFs / animations** and Farm Work card art text
- Some **logos** and stylized comic/SFX bubble art

---

## Translation Model & Credits

- **Dialogue, Speech Bubbles, Diary & Notifications:** Translated locally using **`entai2965/sugoi-v4-ja-en-ctranslate2`** (Sugoi V4 Japanese → English model via CTranslate2) with escape-code preservation.
- **UI, Menus, Database, Choices, Minigames, Quiz & UI Labels:** Translated and edited directly for clean, readable menus.

---

## Requirements

- **Windows** with **Python 3.10+** installed
- **Pillow** (needed to redraw the 43 UI images in English):
  ```bash
  pip install pillow
  ```
  *(If you want text only without image changes, run `apply_patch.py` with `--skip-images`.)*

---

## How to Install (Easy Steps)

1. **Back up your game folder** (copy your entire `いなか暮らしver3.0.2` folder somewhere safe just in case).
2. **Download the `.zip`** from the **Releases** section on this GitHub page.
3. **Extract the `.zip`** anywhere (for example, your Desktop).
4. **Open the extracted folder** and double-click **`apply_patch.bat`**.
5. **Drag and drop your game folder** (`いなか暮らしver3.0.2`, the one containing `Game.exe`) into the window and press **Enter**.
6. Wait a few seconds for it to finish, then launch **`Game.exe`** and play in English!

### Command Line (Optional)
```bash
python apply_patch.py "/path/to/いなか暮らしver3.0.2"
```
To skip patching UI images:
```bash
python apply_patch.py "/path/to/いなか暮らしver3.0.2" --skip-images
```

---

## How to Uninstall / Revert to Japanese

1. Double-click **`restore_backup.bat`**.
2. Drag and drop your game folder into the window and press **Enter**.

All original Japanese files are automatically restored from `_backup_ja/`.

---

## Contributing

All translations are stored in editable JSON files inside [`translations/`](translations/). If you spot typos or awkward phrasing, feel free to fork this repo and open a Pull Request!
