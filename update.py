"""Apply Balance.csv to extracted TACZ default gun data. Standard library, Python 3.9+."""
import argparse
import copy
import csv
import difflib
import json
import math
import os
from pathlib import Path
import re
import tempfile

TABLE = Path(__file__).with_name("Balance.csv")
FIELDS = """id ammo fire_mode rpm bullet_amount distance1 distance2 distance3 damage1
damage2 damage3 damage4 armor_ignore head_shot_multiplier auto.damage semi.damage
burst.damage auto.rpm semi.rpm burst.count burst.bpm burst.min_interval
burst.continuous_shoot aim_time stand move sneak lie aim burst.aim_inaccuracy
burst.other_inaccuracy burst.armor_ignore""".split()
LEGACY_FIELDS = FIELDS.copy()
FIELDS += ["auto.head_shot_multiplier", "burst.head_shot_multiplier"]
FIELDS_13 = FIELDS.copy()
BALLISTICS = ["speed", "gravity", "friction"]
FIELDS += BALLISTICS
FIELDS_14 = FIELDS.copy()
FIELDS += ["life", "knockback"]
FIELDS_15 = FIELDS.copy()
FIELDS += ["weight"]
FIELDS_16 = FIELDS.copy()
TIMINGS = ("aim_time", "sprint_time")
FIELDS += ["sprint_time"]
LAUNCHERS = {"rpg7": "tacz:rpg_rocket", "m320": "tacz:40mm"}
INTEGER = "rpm bullet_amount auto.rpm semi.rpm burst.count burst.bpm burst.continuous_shoot".split()
POSES = "stand move sneak lie aim".split()
BURST = "count bpm min_interval continuous_shoot".split()
SCRIPTS = {"spas_12": "spas_12_gun_logic", "db_short": "db_short_gun_logic",
           "m870": "m870_gun_logic", "m1014": "m1014_gun_logic"}
MODES = {"auto", "burst", "semi"}
COMMENT = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*.*?\*/', re.S)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_table(path=TABLE):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        versions = (FIELDS, FIELDS_16, FIELDS_15, FIELDS_14, FIELDS_13, LEGACY_FIELDS)
        check(sorted(reader.fieldnames or []) in map(sorted, versions),
              "CSV 表头缺失、重复或有未知列")
        for raw in reader:
            try:
                check(None not in raw and None not in raw.values(), "列数不符")
                r = {k: v.strip() for k, v in raw.items() if v.strip()}
                name = r["id"]
                check(re.fullmatch(r"[a-z0-9_]+", name) and name not in rows, "ID 无效或重复")
                check(re.fullmatch(r"[a-z0-9_]+:[a-z0-9_]+", r["ammo"]), "弹药 ID 无效")
                for k in r.keys() - {"id", "ammo", "fire_mode"}:
                    r[k] = (int if k in INTEGER else float)(r[k])
                    check(math.isfinite(r[k]), k + " 须为有限数值")
                check(r.get("weight", 0) >= 0, "重量不能为负")
                check(all(r.get(k, 1) > 0 for k in TIMINGS), "开镜时间和跑射延迟须为正")
                if name in LAUNCHERS:
                    check("life" in raw and set(r) - {"weight", *TIMINGS} == {"id", "ammo", "gravity"}
                          and r["ammo"] == LAUNCHERS[name], "发射器仅支持对应弹药、重力、重量和操控时间")
                    check(r["gravity"] >= 0, "重力无效")
                    rows[name] = r
                    continue
                modes = r["fire_mode"].split("|")
                check(set(modes) <= MODES and len(modes) == len(set(modes)), "开火模式无效")
                r["fire_mode"] = modes
                check(0 < r["distance1"] < r["distance2"] < r["distance3"], "分界应严格递增")
                check(0 <= r["armor_ignore"] <= 1 and r["head_shot_multiplier"] > 0, "穿甲或爆头倍率无效")
                check(r["rpm"] > 0, "射速无效")
                if "speed" in reader.fieldnames:
                    check(r["speed"] > 0 and r["gravity"] >= 0 and 0 <= r["friction"] < 1,
                          "弹速须为正，重力不能为负，阻力须在 [0, 1) 内")
                if "life" in raw:
                    check(r["life"] > 0 and r["knockback"] >= 0, "寿命须为正，击退不能为负")
                check(r["bullet_amount"] > 0 and (r["ammo"] == "tacz:12g" or r["bullet_amount"] == 1),
                      "通用版非霰弹枪固定 1 颗，霰弹枪须为正整数")
                check(all(r.get(k, 0) >= 0 for k in POSES), "散布不能为负")
                for m in MODES:
                    if m not in modes:
                        check(not any(k.startswith(m + ".") for k in r), "未启用的模式有参数 " + m)
                        continue
                    check(r["head_shot_multiplier"] + r.get(m + ".head_shot_multiplier", 0) > 0,
                          "模式爆头倍率须为正")
                    check(0 <= r["armor_ignore"] + r.get(m + ".armor_ignore", 0) <= 1,
                          "模式穿甲率超出范围")
                    if m != "burst":
                        check(r["rpm"] + r[m + ".rpm"] > 0, "模式射速无效")
                    else:
                        n, bpm, period, cont = [r["burst." + k] for k in BURST]
                        check(n > 0 and bpm > 0 and period > (n-1)*60/bpm and cont in (0, 1),
                              "点射组参数无效或组间重叠")
                    dmg = [r["damage"+str(i)] + r[m+".damage"] for i in range(1, 5)]
                    check(all(x >= y > 0 for x, y in zip(dmg, dmg[1:])), "各段须为正且不能递增")
                    check(dmg[-1] + 1e-7 >= dmg[0]/2, "末段低于首段一半")
                rows[name] = r
            except (KeyError, ValueError, OverflowError) as exc:
                raise ValueError(f"CSV 第 {reader.line_num} 行 {raw.get('id')} — {exc}") from exc
    check(rows, "CSV 没有数据")
    return rows


def parse(text):
    """Mask JSONC comments without changing offsets. Reject ambiguous duplicate keys."""
    def no_duplicates(pairs):
        obj = dict(pairs)
        check(len(obj) == len(pairs), "JSON 中有重复键")
        return obj

    masked = COMMENT.sub(lambda m: m[0] if m[0][0] == '"' else " " * len(m[0]), text)
    return json.loads(masked, object_pairs_hook=no_duplicates), masked


def patch(text, updates):
    """Edit only targeted values. Keep comments, ordering and whitespace outside them."""
    before, masked = parse(text)
    after = copy.deepcopy(before)
    edits = []
    nl = "\r\n" if "\r\n" in text else "\n"
    decoder = json.JSONDecoder()

    def skip(i):
        return re.compile(r"\s*").match(masked, i).end()

    def dump(v, indent):
        return json.dumps(v, ensure_ascii=False, allow_nan=False, indent=2).replace("\n", nl + indent)

    def visit(start, obj, changes, indent):
        check(isinstance(obj, dict), "预期 JSON 对象")
        spans = {}
        i = skip(start + 1)
        while masked[i] != "}":
            key, end = decoder.raw_decode(masked, i)
            pos = skip(skip(end) + 1)
            _, end = decoder.raw_decode(masked, pos)
            spans[key] = (pos, end)
            i = skip(end)
            if masked[i] != ",":
                break
            i = skip(i + 1)
        additions = []
        for key, val in changes.items():
            if key in obj and isinstance(val, dict):
                visit(spans[key][0], obj[key], val, indent + "  ")
            elif key not in obj:
                additions.append(json.dumps(key) + ": " + dump(val, indent + "  "))
                obj[key] = val
            elif obj[key] != val:
                edits.append((*spans[key], dump(val, indent + "  ")))
                obj[key] = val
        if additions:
            pos = end if spans else start + 1
            sep = nl + indent + "  "
            edits.append((pos, pos, ("," if spans else "") + sep + ("," + sep).join(additions)))
    visit(skip(0), after, updates, "")
    for start, end, val in sorted(edits, reverse=True):
        text = text[:start] + val + text[end:]
    check(parse(text)[0] == after, "写入结果与计划不符")
    return text


def changes(r, gun, profile, ballistics_only=False, weight_only=False):
    name = r["id"]
    check(gun["ammo"] == r["ammo"], "目标弹药不符，停止以避免套错模板")
    check(not (ballistics_only and weight_only), "仅弹道和仅重量不可同时启用")
    out = {}
    if not ballistics_only and "weight" in r:
        out["weight"] = r["weight"]
    if weight_only:
        return out
    if not ballistics_only:
        out.update({k: r[k] for k in TIMINGS if k in r})
    if name in LAUNCHERS:
        check(isinstance(gun.get("bullet"), dict), "发射器缺少弹丸配置")
        out["bullet"] = {"gravity": r["gravity"]}
        return out
    if "speed" in r:
        out["bullet"] = {k: r[k] for k in BALLISTICS}
        if "life" in r:
            out["bullet"].update(life=r["life"], knockback=r["knockback"])
        modes = gun["fire_mode"] if ballistics_only else r["fire_mode"]
        for mode in modes:
            adj = gun.get("fire_mode_adjust", {}).get(mode, {})
            for key in ("speed", "knockback"):
                if key in r and adj.get(key, 0):
                    out.setdefault("fire_mode_adjust", {}).setdefault(mode, {})[key] = 0
    if ballistics_only:
        check(out, "仅弹道更新需要包含弹道三列的 CSV")
        return out
    if name in SCRIPTS:
        check(gun.get("script") == "tacz:" + SCRIPTS[name], "专用脚本不匹配")
    bullet = gun["bullet"]
    check("extra_damage" in bullet and "damage_adjust" in bullet["extra_damage"], "目标缺少伤害段")
    if name == "m107":
        check(not gun.get("bolt_action_time"), "M107 存在额外拉栓时间，请重新核对周期")
    modes = r["fire_mode"]
    extra = {k: r[k] for k in ("armor_ignore", "head_shot_multiplier")}
    extra["damage_adjust"] = [{"distance": r.get("distance" + str(i), "infinite"),
                               "damage": r["damage" + str(i)]} for i in range(1, 5)]
    out.update(rpm=r["rpm"], fire_mode=modes)
    out.setdefault("bullet", {}).update(damage=r["damage1"], extra_damage=extra)
    if profile == "general":
        out["bullet"]["bullet_amount"] = r["bullet_amount"]
    spread = {k: r[k] for k in POSES if k in r}
    if spread:
        out["inaccuracy"] = spread
    if "burst" in modes:
        out["burst_data"] = {k: r["burst."+k] for k in BURST}
        out["burst_data"]["continuous_shoot"] = bool(r["burst.continuous_shoot"])
    for mode in modes:
        existing = gun.get("fire_mode_adjust", {}).get(mode, {})
        for key in ("damage", "rpm", "aim_inaccuracy", "other_inaccuracy",
                    "armor_ignore", "head_shot_multiplier"):
            col = mode + "." + key
            # The table owns both multipliers. Do not stack a pack's hidden mode
            # adjustments on top. Leave unrelated properties and inactive modes alone.
            default = 0 if key in ("armor_ignore", "head_shot_multiplier") else None
            value = r.get(col, default)
            if value is not None and (value or key in existing):
                out.setdefault("fire_mode_adjust", {}).setdefault(mode, {})[key] = value
    return out


def config_change(path):
    """Only edit the numeric value of TaCZ's global speed setting in [ammo]."""
    check(path.name == "tacz-common.toml" and not path.is_symlink(), "请指定 tacz-common.toml 文件")
    raw = path.read_bytes()
    enc = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    lines = raw.decode(enc).splitlines(keepends=True)
    section = None
    matches = 0
    for i, line in enumerate(lines):
        code = line.partition("#")[0].strip()
        if code.startswith("["):
            section = code
        if section != "[ammo]" or not re.match(r"GlobalBulletSpeedModifier\s*=", code):
            continue
        m = re.fullmatch(r"GlobalBulletSpeedModifier\s*=\s*(\d+(?:\.\d+)?)", code)
        check(m, "弹速倍率格式不支持")
        lines[i] = line.replace(m[1], "1.0", 1)
        matches += 1
    check(matches == 1, "需在 [ammo] 中找到唯一的 GlobalBulletSpeedModifier")
    return path, raw, "".join(lines).encode(enc), None


def plan(pack, table, profile, ballistics_only=False, config=None, *, weight_only=False):
    check(profile in ("general", "ripple"), "未知配置")
    folder = (pack / "data/tacz/data/guns" if pack.name != "guns" else pack).resolve()
    check(folder.is_dir(), "请指定解压后的 tacz_default_gun 或 data/tacz/data/guns 文件夹")
    result = []
    rows = read_table(table)
    if weight_only:
        check(not config, "仅重量模式不修改全局弹速配置")
        check(any("weight" in r for r in rows.values()), "CSV 缺少重量数据")
    if config:
        check(any("speed" in r for r in rows.values()), "配套修改倍率需要新版弹道数据")
    for name, r in rows.items():
        path = folder / (name + "_data.json")
        try:
            check(path.is_file() and path.resolve().parent == folder and not path.is_symlink(),
                  "文件缺失或链接到其他位置")
            raw = path.read_bytes()
            enc = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
            original = raw.decode(enc)
            gun = parse(original)[0]
            text = patch(original, changes(r, gun, profile, ballistics_only, weight_only))
            updated = parse(text)[0]
            count = updated["bullet"].get("bullet_amount", 1)
            check(type(count) is int and count > 0, "弹丸数无效")
            if profile == "ripple" or ballistics_only or weight_only or name in LAUNCHERS:
                check(count == gun["bullet"].get("bullet_amount", 1), "弹丸数意外改变")
            result.append((path, raw, text.encode(enc), count))
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValueError(f"{path.name} — {exc}") from exc
    if config:
        result.append(config_change(config))
    return result


def replace_file(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp_path = Path(tmp.name)
        tmp.write(data)
    try:
        os.replace(tmp_path, path)
    finally:
        tmp_path.unlink(missing_ok=True)


def apply_plan(items):
    written = []
    try:
        for path, old, new, _ in items:
            if old == new:
                continue
            check(path.read_bytes() == old, f"预检后文件有变化，停止更新 {path}")
            replace_file(path, new)
            written.append((path, old, new))
            check(path.read_bytes() == new, f"回读失败 {path}")
    except (Exception, KeyboardInterrupt):
        for path, old, new in reversed(written):
            if path.read_bytes() == new:
                replace_file(path, old)
        raise


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pack", type=Path, help="解压的默认枪包根目录或 guns 文件夹")
    cli.add_argument("--csv", type=Path, default=TABLE)
    cli.add_argument("--profile", required=True, choices=["general", "ripple"],
                     help="general 使用表内弹丸数，ripple 保留目标枪包的全部弹丸数")
    cli.add_argument("--apply", action="store_true", help="通过预检后原地更新，默认只预览")
    cli.add_argument("--diff", action="store_true", help="显示发生变化的行")
    scope = cli.add_mutually_exclusive_group()
    scope.add_argument("--ballistics-only", action="store_true", help="只更新弹道、弹丸寿命与击退，保留弹丸数")
    scope.add_argument("--weight-only", action="store_true", help="只更新重量，保留全部移速修正和时间参数")
    cli.add_argument("--config", type=Path, help="指定 tacz-common.toml 并将全局初速倍率设为 1")
    args = cli.parse_args()
    try:
        items = plan(args.pack, args.csv, args.profile, args.ballistics_only, args.config,
                     weight_only=args.weight_only)
        if args.config:
            print("全局弹速倍率设为 1 的操作会影响所有枪包")
        elif not args.weight_only and any("speed" in r for r in read_table(args.csv).values()):
            print("未指定 --config，保留全局配置。请确认 GlobalBulletSpeedModifier = 1.0")
        changed = [item for item in items if item[1] != item[2]]
        for path, old, new, n in changed:
            if args.weight_only:
                weight = parse(new.decode("utf-8-sig"))[0]["weight"]
                print(f"{path.name}  {weight:g} kg")
            else:
                print(f"{path.name}  {n} 颗/发" if n else f"{path.name}  全局初速倍率 → 1.0")
            if args.diff:
                print("".join(difflib.unified_diff(old.decode("utf-8-sig").splitlines(True),
                                                  new.decode("utf-8-sig").splitlines(True),
                                                  "原文件", "更新后", n=1)))
        if args.apply:
            apply_plan(items)
        print(f"{args.profile} | {len(items)} 项 | {len(changed)} 项变化 | " +
              ("已更新" if args.apply else "仅预览，未写入"))
    except (ValueError, OSError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
