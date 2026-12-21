"""Inaka Kurashi / Country Life (v3.0.2) - English Translation Patcher (Tier 1).

Usage:
  python apply_patch.py "C:/path/to/いなか暮らしver3.0.2"
  python apply_patch.py "C:/path/to/いなか暮らしver3.0.2" --skip-images
  python apply_patch.py "C:/path/to/いなか暮らしver3.0.2" --restore
"""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

PATCH_ROOT = Path(__file__).resolve().parent
TRANS_DIR = PATCH_ROOT / "translations"

DB_FILES = [
    "Actors.json",
    "Armors.json",
    "Classes.json",
    "Enemies.json",
    "Items.json",
    "Skills.json",
    "States.json",
    "Troops.json",
    "Weapons.json",
]
DB_FIELDS = ("name", "description", "message1", "message2", "message3", "message4", "nickname", "profile")

DISABLE_IF_RE = re.compile(r"(\s*\[disableIf:(?:[^\[\]]|\[[^\]]*\])*\]\s*)$")

TIER1_PLUGINS = {
    "TorigoyaMZ_NotifyMessage_AddonGetItem",
    "ZZZ_FishingMinigame",
    "ZZZ_BugHuntMinigame",
    "ZZZ_FarmWorkMinigame",
    "ZZZ_SkillTrees",
    "ZZZ_VarChangeNotify",
    "ZZZ_ProgressBars",
    "ZZZ_HomeworkQuiz",
    "ZZZ_LL_MenuScreenShop",
    "ZZZ_CustomStatusWindow",
    "ZZZ_GachaMinigame",
    "ZZZ_ShopExtensions",
    "ZZZ_SkillUsageLimit",
    "ZZZ_zukan",
    "ZZZ_PresentPlugin",
    "ZZZ_NewGamePlusUnlock",
    "Mobile_NameInputDeleteButton",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, obj, compact: bool = False):
    if compact:
        text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    else:
        text = json.dumps(obj, ensure_ascii=False, indent=2)
    path.write_text(text, encoding="utf-8")


def backup_file(game_dir: Path, backup_dir: Path, rel: Path):
    src = game_dir / rel
    dst = backup_dir / rel
    if not src.exists() or dst.exists():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def restore_backup(game_dir: Path):
    backup_dir = game_dir / "_backup_ja"
    if not backup_dir.exists():
        print(f"No backup found at {backup_dir}")
        sys.exit(1)
    restored = 0
    for root, _, files in os.walk(backup_dir):
        for fn in files:
            src = Path(root) / fn
            rel = src.relative_to(backup_dir)
            dst = game_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            restored += 1
    print(f"Restored {restored} original Japanese files from {backup_dir}")


def translate_choice(raw: str, choices_map: dict) -> tuple[str, bool]:
    if not isinstance(raw, str):
        return raw, False
    m = DISABLE_IF_RE.search(raw)
    suffix = m.group(1) if m else ""
    base = raw[: len(raw) - len(suffix)].strip()
    if base in choices_map:
        return choices_map[base] + suffix, True
    return raw, False


def replace_nested_json_strings(obj, mapping: dict) -> tuple[object, int]:
    """Recursively translate strings inside RPG Maker MZ nested-JSON plugin params."""
    changed = 0
    if isinstance(obj, str):
        if obj in mapping:
            return mapping[obj], 1
        s = obj.strip()
        if (s.startswith("{") and s.endswith("}")) or (s.startswith("[") and s.endswith("]")):
            try:
                parsed = json.loads(s)
                new_parsed, c = replace_nested_json_strings(parsed, mapping)
                if c > 0:
                    return json.dumps(new_parsed, ensure_ascii=False, separators=(",", ":")), c
            except Exception:
                pass
        return obj, 0
    elif isinstance(obj, list):
        out = []
        for x in obj:
            nx, c = replace_nested_json_strings(x, mapping)
            out.append(nx)
            changed += c
        return out, changed
    elif isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            nv, c = replace_nested_json_strings(v, mapping)
            out[k] = nv
            changed += c
        return out, changed
    return obj, 0


def apply_patch(game_dir: Path, skip_images: bool = False):
    if not (game_dir / "data" / "System.json").exists():
        print(f"ERROR: Could not find data/System.json inside {game_dir}")
        sys.exit(1)

    backup_dir = game_dir / "_backup_ja"
    print(f"Game directory: {game_dir}")
    print(f"Backup folder:  {backup_dir}")

    # Load translation dictionaries
    sys_t = load_json(TRANS_DIR / "system.json")
    db_t = load_json(TRANS_DIR / "database.json")
    speakers_t = load_json(TRANS_DIR / "speakers.json")
    choices_t = load_json(TRANS_DIR / "choices.json")
    overlays_t = load_json(TRANS_DIR / "overlays.json")
    plugins_t = load_json(TRANS_DIR / "plugins.json")
    plugin_js_t = load_json(TRANS_DIR / "plugin_js.json")

    # Optional Tier 2 dictionaries (story dialogue, bubbles, diary, random notify, quiz trivia)
    dialogue_t = load_json(TRANS_DIR / "dialogue.json") if (TRANS_DIR / "dialogue.json").exists() else {}
    bubbles_t = load_json(TRANS_DIR / "bubbles.json") if (TRANS_DIR / "bubbles.json").exists() else {}
    diary_t = load_json(TRANS_DIR / "diary.json") if (TRANS_DIR / "diary.json").exists() else {}
    random_notify_t = load_json(TRANS_DIR / "random_notify.json") if (TRANS_DIR / "random_notify.json").exists() else {}
    quiz_qa_t = load_json(TRANS_DIR / "quiz_qa.json") if (TRANS_DIR / "quiz_qa.json").exists() else []
    script_vars_t = load_json(TRANS_DIR / "script_vars.json") if (TRANS_DIR / "script_vars.json").exists() else {}
    sv_355 = script_vars_t.get("355_655", {})
    sv_111 = script_vars_t.get("111", {})

    stats = {}

    # 1. package.json & index.html
    pkg_rel = Path("package.json")
    backup_file(game_dir, backup_dir, pkg_rel)
    pkg = load_json(game_dir / pkg_rel)
    if isinstance(pkg.get("window"), dict):
        pkg["window"]["title"] = sys_t["title"]
    save_json(game_dir / pkg_rel, pkg)

    idx_rel = Path("index.html")
    backup_file(game_dir, backup_dir, idx_rel)
    idx_txt = (game_dir / idx_rel).read_text(encoding="utf-8")
    idx_txt = re.sub(r"<title>.*?</title>", f"<title>{sys_t['title']}</title>", idx_txt, flags=re.S)
    (game_dir / idx_rel).write_text(idx_txt, encoding="utf-8")

    # 2. System.json
    sys_rel = Path("data") / "System.json"
    backup_file(game_dir, backup_dir, sys_rel)
    sys_data = load_json(game_dir / sys_rel)
    sys_data["gameTitle"] = sys_t["title"]
    sys_data["currencyUnit"] = sys_t["currency"]
    term_map = sys_t["terms"]
    sys_terms_changed = 0

    def map_terms(o):
        nonlocal sys_terms_changed
        if isinstance(o, str) and o in term_map:
            sys_terms_changed += 1
            return term_map[o]
        elif isinstance(o, list):
            return [map_terms(x) for x in o]
        elif isinstance(o, dict):
            return {k: map_terms(v) for k, v in o.items()}
        return o

    sys_data["terms"] = map_terms(sys_data.get("terms", {}))
    vars_list = sys_data.get("variables", [])
    vars_changed = 0
    for vid_str, en_name in sys_t.get("watchedVariables", {}).items():
        vid = int(vid_str)
        if vid < len(vars_list):
            vars_list[vid] = en_name
            vars_changed += 1
    save_json(game_dir / sys_rel, sys_data, compact=True)
    stats["System.json terms"] = sys_terms_changed
    stats["Watched variables"] = vars_changed

    # 3. Database JSONs
    db_changed = 0
    for fn in DB_FILES:
        rel = Path("data") / fn
        if not (game_dir / rel).exists():
            continue
        backup_file(game_dir, backup_dir, rel)
        arr = load_json(game_dir / rel)
        for entry in arr:
            if not entry:
                continue
            for fld in DB_FIELDS:
                v = entry.get(fld)
                if isinstance(v, str) and v in db_t:
                    entry[fld] = db_t[v]
                    db_changed += 1
        save_json(game_dir / rel, arr, compact=True)
    stats["Database entries"] = db_changed

    # 4. Events (CommonEvents + Map001..Map020): speakers, choices, overlays, dialogue, event bubbles, script vars
    ev_speakers = ev_choices = ev_overlays = ev_dialogue = ev_bubbles = ev_script_vars = 0
    tp_map = overlays_t.get("TextPicture::set", {})
    nm_map = overlays_t.get("TorigoyaMZ_NotifyMessage::notify", {})
    cs_map = overlays_t.get("ZZZ_CustomStatusWindow::ShowStatus", {})

    def patch_cmd_list(cmds):
        nonlocal ev_speakers, ev_choices, ev_overlays, ev_dialogue, ev_bubbles, ev_script_vars
        for cmd in cmds:
            code = cmd.get("code")
            params = cmd.get("parameters", [])
            if code == 101 and len(params) >= 5 and params[4] in speakers_t:
                params[4] = speakers_t[params[4]]
                ev_speakers += 1
            elif code == 401 and params and isinstance(params[0], str) and params[0] in dialogue_t:
                params[0] = dialogue_t[params[0]]
                ev_dialogue += 1
            elif code in (355, 655) and params and isinstance(params[0], str) and params[0] in sv_355:
                params[0] = sv_355[params[0]]
                ev_script_vars += 1
            elif code == 111 and len(params) >= 2 and params[0] == 12 and isinstance(params[1], str) and params[1] in sv_111:
                params[1] = sv_111[params[1]]
                ev_script_vars += 1
            elif code == 102 and params and isinstance(params[0], list):
                for i, ch in enumerate(params[0]):
                    new_ch, ok = translate_choice(ch, choices_t)
                    if ok:
                        params[0][i] = new_ch
                        ev_choices += 1
            elif code == 402 and len(params) >= 2 and isinstance(params[1], str):
                new_ch, ok = translate_choice(params[1], choices_t)
                if ok:
                    params[1] = new_ch
            elif code == 357 and len(params) >= 4 and isinstance(params[3], dict):
                key = f"{params[0]}::{params[1]}"
                p3 = params[3]
                if key == "TextPicture::set" and p3.get("text") in tp_map:
                    p3["text"] = tp_map[p3["text"]]
                    ev_overlays += 1
                elif key == "TorigoyaMZ_NotifyMessage::notify" and p3.get("message") in nm_map:
                    p3["message"] = nm_map[p3["message"]]
                    ev_overlays += 1
                elif key == "ZZZ_CustomStatusWindow::ShowStatus":
                    for fld in ("ageText", "jobText"):
                        if p3.get(fld) in cs_map:
                            p3[fld] = cs_map[p3[fld]]
                            ev_overlays += 1
                elif key in ("ZZZ_Fukidashi::ShowBubbleManualInputSimple", "ZZZ_Fukidashi::ShowBubblePicture"):
                    if p3.get("text") in bubbles_t:
                        p3["text"] = bubbles_t[p3["text"]]
                        ev_bubbles += 1

    data_dir = game_dir / "data"
    for fn in sorted(os.listdir(data_dir)):
        if fn == "CommonEvents.json":
            rel = Path("data") / fn
            backup_file(game_dir, backup_dir, rel)
            cev = load_json(game_dir / rel)
            for ev in cev:
                if ev and ev.get("list"):
                    patch_cmd_list(ev["list"])
            save_json(game_dir / rel, cev, compact=True)
        elif fn.startswith("Map") and fn != "MapInfos.json" and fn.endswith(".json"):
            rel = Path("data") / fn
            backup_file(game_dir, backup_dir, rel)
            mdata = load_json(game_dir / rel)
            for ev in mdata.get("events", []):
                if not ev:
                    continue
                for pg in ev.get("pages", []):
                    patch_cmd_list(pg.get("list", []))
            save_json(game_dir / rel, mdata, compact=True)

    stats["Speaker names"] = ev_speakers
    stats["Choices"] = ev_choices
    stats["Overlays"] = ev_overlays
    stats["Dialogue (401)"] = ev_dialogue
    stats["Event bubbles"] = ev_bubbles
    stats["Script vars / conds"] = ev_script_vars

    # 5. js/plugins.js
    pjs_rel = Path("js") / "plugins.js"
    backup_file(game_dir, backup_dir, pjs_rel)
    ptxt = (game_dir / pjs_rel).read_text(encoding="utf-8")
    m = re.search(r"(.*?var \$plugins\s*=\s*)(\[.*\])(\s*;?\s*)$", ptxt, re.S)
    if not m:
        raise RuntimeError("Could not parse js/plugins.js")
    prefix, arr_txt, suffix = m.group(1), m.group(2), m.group(3)
    plugins = json.loads(arr_txt)
    plugin_param_changes = 0

    for p in plugins:
        if not p.get("status"):
            continue
        pname = p.get("name")
        if pname in TIER1_PLUGINS and pname in plugins_t:
            p["parameters"], c = replace_nested_json_strings(p["parameters"], plugins_t[pname])
            plugin_param_changes += c
        elif pname == "ZZZ_DiaryAchievement" and "ZZZ_DiaryAchievement" in plugins_t:
            dm = plugins_t["ZZZ_DiaryAchievement"]
            for k in ("DiaryTitle", "AchievementTitle", "AllGenreLabel", "AllClearModeLabel"):
                v = p["parameters"].get(k)
                if v in dm:
                    p["parameters"][k] = dm[v]
                    plugin_param_changes += 1
            if "GenreList" in p["parameters"]:
                gl = json.loads(p["parameters"]["GenreList"])
                new_gl = [dm.get(x, x) for x in gl]
                plugin_param_changes += sum(1 for a, b in zip(gl, new_gl) if a != b)
                p["parameters"]["GenreList"] = json.dumps(new_gl, ensure_ascii=False, separators=(",", ":"))
            if "AchievementList" in p["parameters"]:
                al = json.loads(p["parameters"]["AchievementList"])
                new_al = []
                for item_str in al:
                    item = json.loads(item_str)
                    if item.get("genre") in dm:
                        item["genre"] = dm[item["genre"]]
                        plugin_param_changes += 1
                    for fld in ("name", "description"):
                        if item.get(fld) in diary_t:
                            item[fld] = diary_t[item[fld]]
                            plugin_param_changes += 1
                    new_al.append(json.dumps(item, ensure_ascii=False, separators=(",", ":")))
                p["parameters"]["AchievementList"] = json.dumps(new_al, ensure_ascii=False, separators=(",", ":"))
        elif pname == "ZZZ_Fukidashi" and bubbles_t:
            if "messageGroups" in p["parameters"]:
                mgs, c = replace_nested_json_strings(p["parameters"]["messageGroups"], bubbles_t)
                p["parameters"]["messageGroups"] = mgs
                plugin_param_changes += c
            if "mgStylePatterns" in p["parameters"]:
                sps = json.loads(p["parameters"]["mgStylePatterns"])
                new_sps = []
                for s_str in sps:
                    sd = json.loads(s_str)
                    if sd.get("mgVerticalText") == "true":
                        sd["mgVerticalText"] = "false"
                        plugin_param_changes += 1
                    new_sps.append(json.dumps(sd, ensure_ascii=False, separators=(",", ":")))
                p["parameters"]["mgStylePatterns"] = json.dumps(new_sps, ensure_ascii=False, separators=(",", ":"))
        elif pname == "ZZZ_RandomNotifyMessage" and random_notify_t:
            p["parameters"], c = replace_nested_json_strings(p["parameters"], random_notify_t)
            plugin_param_changes += c

    (game_dir / pjs_rel).write_text(prefix + json.dumps(plugins, ensure_ascii=False) + suffix, encoding="utf-8")
    stats["Plugin params"] = plugin_param_changes

    # 6. js/plugins/*.js hardcoded UI strings
    js_changes = 0
    for fn, pairs in plugin_js_t.items():
        rel = Path("js") / "plugins" / fn
        if not (game_dir / rel).exists():
            continue
        backup_file(game_dir, backup_dir, rel)
        txt = (game_dir / rel).read_text(encoding="utf-8")
        for old, new in pairs:
            cnt = txt.count(old)
            if cnt > 0:
                txt = txt.replace(old, new)
                js_changes += cnt
        if fn == "ZZZ_HomeworkQuiz.js" and quiz_qa_t:
            for old, new in quiz_qa_t:
                cnt = txt.count(old)
                if cnt > 0:
                    txt = txt.replace(old, new)
                    js_changes += cnt
        (game_dir / rel).write_text(txt, encoding="utf-8")
    stats["Plugin JS strings"] = js_changes

    # 7. UI Images (.png_)
    if not skip_images:
        try:
            sys.path.insert(0, str(PATCH_ROOT / "ui_patch"))
            from patch_ui_images import (
                BUTTON_MAP,
                INTRO_MAP,
                MAP_AREA_MAP,
                NAME_MAP,
                SHRINE_BTN_MAP,
                SHRINE_TEXT_MAP,
                TIME_BUBBLE_MAP,
                TOKUSEI_MAP,
                patch_all_ui_images,
            )

            img_rels = (
                [Path("img/pictures") / f for f in BUTTON_MAP]
                + [Path("img/pictures/UI-action.png_"), Path("img/pictures/danmen-off.png_"),
                   Path("img/pictures/danmen-on.png_"), Path("img/pictures/skill-today.png_")]
                + [Path("img/pictures/name") / f for f in NAME_MAP]
                + [Path("img/pictures/name") / f for f in INTRO_MAP]
                + [Path("img/pictures") / f for f in TOKUSEI_MAP]
                + [Path("img/pictures") / f for f in MAP_AREA_MAP]
                + [Path("img/pictures/ss/game") / f for f in SHRINE_BTN_MAP]
                + [Path("img/pictures/ss/game") / f for f in SHRINE_TEXT_MAP]
                + [Path("img/pictures/ss/sd") / f for f in TIME_BUBBLE_MAP]
                + [Path("img/titles2/いなか暮らし.png_")]
            )
            for rel in img_rels:
                backup_file(game_dir, backup_dir, rel)

            img_count = patch_all_ui_images(game_dir)
            stats["UI images patched"] = img_count
        except ImportError:
            print("WARNING: Pillow (PIL) not installed — skipping UI image patching. Run: pip install pillow")
            stats["UI images patched"] = 0
    else:
        stats["UI images patched"] = "skipped"

    print("\n=== PATCH COMPLETE ===")
    for k, v in stats.items():
        print(f"  {k:22s}: {v}")
    print(f"\nOriginal files safely backed up to: {backup_dir}")


def main():
    parser = argparse.ArgumentParser(description="Apply English Tier 1 patch to Inaka Kurashi (v3.0.2).")
    parser.add_argument("game_dir", nargs="?", default=".", help="Path to the game folder containing Game.exe")
    parser.add_argument("--skip-images", action="store_true", help="Skip redrawing encrypted UI .png_ images")
    parser.add_argument("--restore", action="store_true", help="Restore original Japanese files from _backup_ja/")
    args = parser.parse_args()

    gd = Path(args.game_dir).resolve()
    if args.restore:
        restore_backup(gd)
    else:
        apply_patch(gd, skip_images=args.skip_images)


if __name__ == "__main__":
    main()
