"""Regression tests with synthetic JSONC. No Minecraft installation needed."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

import update as u


def fixture(row):
    gun = {"ammo": row["ammo"], "rpm": 777,
           "bullet": {"bullet_amount": 7, "speed": 321, "extra_damage": {"damage_adjust": []}},
           "fire_mode_adjust": {m: {"armor_ignore": -.2, "head_shot_multiplier": .25,
                                    "speed": -7, "knockback": .4} for m in u.MODES},
           "note": "https://example.com/a//b", "unknown": [1, 2, 3]}
    gun["fire_mode_adjust"]["auto"].update(damage=-9, rpm=90)
    if row["id"] in u.SCRIPTS:
        gun["script"] = "tacz:" + u.SCRIPTS[row["id"]]
    return "// test 中文\r\n" + json.dumps(gun, indent=2).replace("\n", "\r\n")


def simulate(row, profile):
    text = fixture(row)
    def apply_once(s):
        return u.patch(s, u.changes(row, u.parse(s)[0], profile))

    edited = apply_once(text)
    assert apply_once(edited) == edited
    assert edited.startswith("// test 中文\r\n")
    return u.parse(edited)[0]


class BalanceTest(unittest.TestCase):
    def setUp(self):
        self.rows = u.read_table()

    def test_profiles_and_modes(self):
        self.assertEqual(len(self.rows), 47)
        self.assertEqual(sum(len(r.get("fire_mode", [])) for r in self.rows.values()), 76)
        for r in self.rows.values():
            if r["id"] in u.LAUNCHERS:
                continue
            for profile in ("general", "ripple"):
                with self.subTest(gun=r["id"], profile=profile):
                    g = simulate(r, profile)
                    b = g["bullet"]
                    self.assertEqual(b["bullet_amount"], r["bullet_amount"] if profile == "general" else 7)
                    self.assertEqual(g["note"], "https://example.com/a//b")
                    for key in [*u.BALLISTICS, "life", "knockback"]:
                        self.assertEqual(b[key], r[key])
                    self.assertEqual(g["fire_mode"], r["fire_mode"])
                    for m in u.MODES:
                        adj = g["fire_mode_adjust"][m]
                        self.assertEqual(adj["speed"], 0 if m in g["fire_mode"] else -7)
                        self.assertEqual(adj["knockback"], 0 if m in g["fire_mode"] else .4)
                        for key, original in (("armor_ignore", -.2), ("head_shot_multiplier", .25)):
                            if m in g["fire_mode"]:
                                self.assertAlmostEqual(b["extra_damage"][key] + adj[key],
                                                       r[key] + r.get(m + "." + key, 0))
                            else:
                                self.assertEqual(adj[key], original)
                    points = b["extra_damage"]["damage_adjust"]
                    self.assertEqual([d["distance"] for d in points],
                                     [r["distance1"], r["distance2"], r["distance3"], "infinite"])
                    for m in g["fire_mode"]:
                        mod = g["fire_mode_adjust"].get(m, {})
                        for i, d in enumerate(points, 1):
                            self.assertAlmostEqual(d["damage"] + mod.get("damage", 0),
                                                   r[f"damage{i}"] + r[m + ".damage"])
                        if m != "burst":
                            self.assertEqual(g["rpm"] + mod.get("rpm", 0), r["rpm"] + r[m + ".rpm"])
                        else:
                            self.assertEqual(g["burst_data"]["count"], r["burst.count"])

    def test_release_values(self):
        def gun(name):
            return simulate(self.rows[name], "general")
        self.assertEqual(gun("m107")["rpm"], 135)
        for name in ("m95", "m107"):
            self.assertEqual(gun(name)["bullet"]["extra_damage"]["head_shot_multiplier"], 2)
        for name, ads, sprint in [("m249", .245, .265), ("fn_evolys", .225, .240),
                                  ("m95", .235, .275), ("minigun", .220, .440)]:
            self.assertEqual((gun(name)["aim_time"], gun(name)["sprint_time"]), (ads, sprint))
        self.assertEqual(gun("b93r")["burst_data"]["count"], 3)
        self.assertEqual(gun("p90")["fire_mode"], ["auto", "semi"])
        self.assertEqual(gun("m1014")["fire_mode"], ["semi"])
        self.assertEqual(gun("m870")["bullet"]["bullet_amount"], 12)
        for name, mode, damages in [
            ("spas_12", "burst", [50, 42, 34, 25]),
            ("mk14", "auto", [10.5, 9.79, 9.07, 8.3]),
            ("vector45", "semi", [11, 10.04, 9.04, 7.99]),
        ]:
            g = gun(name)
            delta = g["fire_mode_adjust"][mode]["damage"]
            pts = g["bullet"]["extra_damage"]["damage_adjust"]
            self.assertEqual([round(d["damage"] + delta, 2) for d in pts], damages)

    def test_armor_and_headshots(self):
        for name, ap, headshots in [
            ("mk14", .65, {"semi": 1.8, "auto": 1.7}),
            ("fn_fal", .65, {"semi": 1.7, "auto": 1.6}),
            ("hk_g3", .65, {"semi": 1.7, "auto": 1.6}),
            ("scar_h", .65, {"semi": 1.7, "auto": 1.6}),
            ("sks_tactical", .65, {"semi": 1.7}),
            ("spr15hb", .60, {"semi": 1.7, "burst": 1.6}),
            ("m700", .70, {"semi": 1.9}),
            ("springfield1873", .50, {"semi": 1.8}),
            ("m249", .60, {"auto": 1.5}),
            ("rpk", .65, {"auto": 1.5, "semi": 1.5}),
            ("minigun", .65, {"auto": 1.5, "burst": 1.5}),
            ("fn_evolys", .70, {"auto": 1.6}),
            ("spas_12", .10, {"semi": 1.2, "burst": 1.2}),
        ]:
            with self.subTest(gun=name):
                gun = simulate(self.rows[name], "general")
                base = gun["bullet"]["extra_damage"]
                for mode, expected in headshots.items():
                    adj = gun["fire_mode_adjust"][mode]
                    self.assertAlmostEqual(base["armor_ignore"] + adj["armor_ignore"], ap)
                    self.assertAlmostEqual(base["head_shot_multiplier"] + adj["head_shot_multiplier"],
                                           expected)

    def test_m16a4_auto(self):
        for profile in ("general", "ripple"):
            with self.subTest(profile=profile):
                gun = simulate(self.rows["m16a4"], profile)
                self.assertEqual(gun["fire_mode"], ["burst", "semi", "auto"])
                mode = gun["fire_mode_adjust"]["auto"]
                self.assertEqual(gun["rpm"] + mode["rpm"], 765)
                self.assertEqual(mode.get("damage", 0), 0)
                self.assertEqual(gun["bullet"]["bullet_amount"], 1 if profile == "general" else 7)

    def test_semi_and_burst_rifles(self):
        for name, rpm, semi, burst in [
            ("sks_tactical", 450, [15.50, 13.91, 12.28, 10.54], None),
            ("spr15hb", 420, [14.60, 13.50, 12.38, 11.18],
             (2, 750, .210, True, [11.80, 10.70, 9.58, 8.38])),
            ("m16a4", 450, [11.10, 10.26, 9.38, 8.46],
             (3, 937, .240, False, [9.10, 8.26, 7.38, 6.46])),
        ]:
            with self.subTest(gun=name):
                g = simulate(self.rows[name], "general")
                offsets = g["fire_mode_adjust"]
                self.assertEqual(g["rpm"] + offsets.get("semi", {}).get("rpm", 0), rpm)
                pts = g["bullet"]["extra_damage"]["damage_adjust"]
                for mode in g["fire_mode"]:
                    delta = offsets.get(mode, {}).get("damage", 0)
                    self.assertEqual([round(p["damage"] + delta, 2) for p in pts],
                                     semi if mode == "semi" else burst[-1])
                if burst:
                    data = g["burst_data"]
                    self.assertEqual((data["count"], data["bpm"], data["min_interval"],
                                      data["continuous_shoot"]), burst[:4])
                else:
                    self.assertEqual(g["fire_mode"], ["semi"])

    def test_ballistics_only(self):
        row = self.rows["m4a1"]
        gun = u.parse(fixture(row))[0]
        gun["fire_mode"] = ["semi"]
        edits = u.changes(row, gun, "general", ballistics_only=True)
        self.assertEqual(edits, {"bullet": {"speed": 960, "gravity": .0245, "friction": .02,
                                            "life": .7, "knockback": .11},
                                 "fire_mode_adjust": {"semi": {"speed": 0, "knockback": 0}}})
        self.assertEqual(self.rows["m870"]["speed"], 180)
        for fields in [u.LEGACY_FIELDS, u.FIELDS_13, u.FIELDS_14, u.FIELDS_15, u.FIELDS_16]:
            with tempfile.TemporaryDirectory() as td:
                path = Path(td) / "legacy.csv"
                with path.open("w", encoding="utf-8", newline="") as f:
                    writer = csv.DictWriter(f, fields, extrasaction="ignore")
                    writer.writeheader()
                    writer.writerow(dict(row, fire_mode="|".join(row["fire_mode"])))
                legacy = u.read_table(path)["m4a1"]
                old = simulate(legacy, "general")
                self.assertNotIn("sprint_time", legacy)
                if fields == u.FIELDS_16:
                    self.assertEqual(old["weight"], row["weight"])
                    continue
                self.assertNotIn("weight", old)
                if fields == u.FIELDS_15:
                    self.assertEqual(old["bullet"]["life"], .7)
                    continue
                self.assertNotIn("life", old["bullet"])
                self.assertEqual(old["fire_mode_adjust"]["semi"]["knockback"], .4)
                if fields == u.FIELDS_14:
                    self.assertEqual(old["bullet"]["speed"], 960)
                    continue
                self.assertEqual(old["bullet"]["speed"], 321)
                self.assertEqual(old["fire_mode_adjust"]["semi"]["speed"], -7)
                with self.assertRaises(ValueError):
                    u.changes(legacy, gun, "ripple", ballistics_only=True)

    def test_launchers_and_gravity(self):
        for name, row in self.rows.items():
            self.assertEqual(row["gravity"], 0 if name == "rpg7" else .0245)
        for name in ("m320", "rpg7"):
            row = self.rows[name]
            for profile in ("general", "ripple"):
                for only in (True, False):
                    gun = u.parse(fixture(row))[0]
                    expected = {"bullet": {"gravity": row["gravity"]}}
                    if not only:
                        expected.update(weight=row["weight"], aim_time=row["aim_time"],
                                        sprint_time=row["sprint_time"])
                    self.assertEqual(u.changes(row, gun, profile, only), expected)
                    gun["ammo"] = "tacz:9mm"
                    with self.assertRaises(ValueError):
                        u.changes(row, gun, profile, only)

    def test_weight_preserves_movement(self):
        keep = {"timeless50", "spr15hb", "sks_tactical", "qbz_95", "db_short", "db_long"}
        self.assertEqual({k for k, r in self.rows.items() if "weight" not in r}, keep)
        self.assertEqual(self.rows["glock_17"]["weight"], .705)
        self.assertEqual(self.rows["m95"]["weight"], 11.235)
        for name, r in self.rows.items():
            g = u.parse(fixture(r))[0]
            g.update(fire_mode=["semi"], aim_time=.123, sprint_time=.2,
                     movement_speed={"aim": -.15, "base": 0, "reload": .1})
            for profile in ("ripple", "general"):
                change = u.changes(r, g, profile, weight_only=True)
                expected = {} if name in keep else {"weight": r["weight"]}
                self.assertEqual(change, expected)
                full = u.changes(r, g, profile)
                self.assertNotIn("movement_speed", full)
                self.assertEqual({k: full[k] for k in expected}, expected)
                ballistic = u.changes(r, g, profile, ballistics_only=True)
                self.assertNotIn("weight", ballistic)
                self.assertNotIn("movement_speed", ballistic)
                for key in ("aim_time", "sprint_time"):
                    self.assertGreater(r[key], 0)
                    self.assertEqual(full[key], r[key])
                    self.assertNotIn(key, ballistic)
                after = u.parse(u.patch(json.dumps(g), change))[0]
                for field in ("aim_time", "sprint_time", "movement_speed", "bullet"):
                    self.assertEqual(after[field], g[field])

    def test_global_speed_config(self):
        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / "tacz-common.toml"
            line = b"\tGlobalBulletSpeedModifier = 2.0 # keep 2.0\r\n"
            prefix = b"\xef\xbb\xbf[other]\r\n" + line + b"[ammo]\r\n#" + line
            cfg.write_bytes(prefix + line)
            change = u.config_change(cfg)
            self.assertEqual(change[2], prefix + line.replace(b"2.0", b"1.0", 1))
            u.apply_plan([change])
            self.assertEqual(u.config_change(cfg)[2], cfg.read_bytes())
            for extra in (b"", line + line, line.replace(b"2.0", b"false")):
                cfg.write_bytes(prefix + extra)
                with self.assertRaises(ValueError):
                    u.config_change(cfg)

    def test_bad_csv(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.csv"
            with u.TABLE.open(encoding="utf-8-sig") as src:
                records = list(csv.DictReader(src))
            for key, val in [("distance2", "1"), ("id", "../wrong"), ("rpm", "0"),
                             ("damage1", "nan"), ("armor_ignore", "1.2"), ("bullet_amount", "2"),
                             ("auto.head_shot_multiplier", "-2"), ("speed", "0"), ("gravity", "-1"),
                             ("friction", "1"), ("friction", ""), ("speed", "inf"),
                             ("life", "0"), ("life", ""), ("knockback", "-1"),
                             ("weight", "-1"), ("weight", "nan")]:
                with p.open("w", encoding="utf-8", newline="") as dst:
                    writer = csv.DictWriter(dst, fieldnames=u.FIELDS)
                    writer.writeheader()
                    writer.writerow(dict(records[0], **{key: val}))
                with self.assertRaises(ValueError):
                    u.read_table(p)

    def test_preflight_and_rollback(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td) / "guns"
            folder.mkdir()
            for name, row in self.rows.items():
                (folder / (name + "_data.json")).write_bytes(fixture(row).encode("utf-8-sig"))
            todo = u.plan(folder, u.TABLE, "ripple")
            last = todo[-1][0]
            last.write_bytes(b'{"ammo":"wrong"}')
            with self.assertRaises(ValueError):
                u.plan(folder, u.TABLE, "ripple")
            with self.assertRaises(ValueError):
                u.apply_plan(todo)
            for path, raw, _, _ in todo[:-1]:
                self.assertEqual(path.read_bytes(), raw)
            last.write_bytes(todo[-1][1])
            u.apply_plan(todo)
            for _, raw, new, n in u.plan(folder, u.TABLE, "ripple"):
                self.assertEqual(raw, new)
                self.assertEqual(n, 7)
                self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))


if __name__ == "__main__":
    unittest.main()
