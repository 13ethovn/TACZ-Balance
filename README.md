# TACZ Balance

为 Minecraft 的 TaCZ 默认枪包做的一套平衡参数。用口径和原有伤害确定大致强度，再按 40 HP 无甲躯干的击杀发数、TTK 和持续输出微调。原先的 [Ammo](https://github.com/13ethovn/Ammo) 保留为按弹药分类的独立版本。

**1.7 覆盖 45 把枪、76 个射击模式，另有 2 把发射器更新重力、重量、开镜时间和跑射延迟。** 以 Minecraft 1.20.1、TaCZ 1.1.8-hotfix 为核对环境。涟漪之篇使用 0.2.57 的默认枪包。新版弹道按全局初速倍率 **1.0** 计算。

| 文件 | 用途 |
| --- | --- |
| [TACZ-Balance.xlsx](TACZ-Balance.xlsx) | 从「定稿总览」看全部参数，从「各段输出」比较四段 TTK 和 DPS。其余工作表保留推导、旧值和模拟结果 |
| [Balance.csv](Balance.csv) | 每把枪一行，更新器的唯一数据输入。只含匹配键和需要写入的参数 |
| [update.py](update.py) | 校验、预览、应用。Python 3.9 及以上，无第三方依赖 |
| [METHOD.md](METHOD.md) | 面向新枪包的平衡流程、公式、案例和验收方法 |
| [HANDLING.md](HANDLING.md) | 默认包 47 件武器的开镜时间和跑射延迟，含默认值与平衡版对照 |
| [WEIGHT.md](WEIGHT.md) | 默认重量、平衡版重量及参考来源，含裸枪持枪、开镜与换弹的相对移速 |
| [test_update.py](test_update.py) | 用人造配置做回归测试，无需安装 Minecraft |

## 快速开始

下载并解压仓库，在该目录打开终端。把下面的路径换成实际的 **tacz_default_gun** 文件夹，也可以直接指向其下的 **data/tacz/data/guns**。脚本只处理解压后的文件，不能直接修改 JAR 或 ZIP。

在 PowerShell 中预览通用版。只有带 `--apply` 的命令才会改文件。

```powershell
$pack = 'D:\Minecraft\tacz\tacz_default_gun'
python update.py $pack --profile general --diff
python update.py $pack --profile general --apply
```

使用涟漪之篇时，改用下面这一组。若系统使用 `py` 或 `python3`，替换命令中的 `python` 即可。

```powershell
$pack = 'D:\Minecraft\versions\涟漪之篇\tacz\tacz_default_gun'
python update.py $pack --profile ripple --diff
python update.py $pack --profile ripple --apply
```

| 配置 | 非霰弹枪 | 霰弹枪 |
| --- | --- | --- |
| `general` | 每发 1 颗 | 与本版模拟相同。AA12 为 20，M1014、SPAS-12、DB-4 各 16，M870 为 12，DB-2 每管 32 |
| `ripple` | 保持目标文件原值 | 保持目标文件原值 |

**两种配置择一执行。** ripple 跳过弹丸数字段，保留执行时的文件内容。若先对同一目录应用 general，再执行 ripple，无法自动恢复最初的颗数。切换版本请从各自干净的枪包开始。DB-2 齐射由脚本处理两发，无需在 CSV 内把伤害或颗数翻倍。

更新前关闭游戏并保留可恢复的原包。预检会检查表头、数值、每行对应文件、弹药和部分专用脚本。任一行不通过则整批停止。写入时逐文件替换并回读，普通异常时尝试回滚已写入项。脚本不会生成永久备份。更新后重启游戏，针对开火模式、拉栓和命中进行实测。

## 1.7 开镜时间与跑射延迟

完整应用时写入 47 件武器的两项时间。按枪种和空枪带空匣重量安排，保留原有动作移速修正。M134 的站姿腰射散布从 2.25 收至 0.90，开镜收益小于其他机枪，开镜时间从 250 ms 缩短到 220 ms，跑射仍为 440 ms。详见[全部时间与散布比较](HANDLING.md)。

若之前只应用了弹道或重量，按上方快速开始执行完整更新。涟漪之篇使用 `--profile ripple`，同时核对 `GlobalBulletSpeedModifier = 1.0`。下方分项命令只写入选定属性。

## 1.6 空枪重量

采用空枪装空弹匣的重量，固定弹仓按空仓，弹链武器不计弹箱。没有唯一实枪原型的 6 个改型保留目标重量。称重条件和估算见 [重量与移速](WEIGHT.md)。原有换弹、开镜和普通持枪移速修正均保留。

整套更新已包括重量。若要单独更新重量，请使用以下命令。两种 profile 在此模式下都只改 `weight`，不传 `--config`。

```powershell
python update.py $pack --profile ripple --weight-only --diff
python update.py $pack --profile ripple --weight-only --apply
```

## 1.5 弹丸寿命、击退与重力

常规枪械沿用 [Ammo.csv](https://github.com/13ethovn/Ammo/blob/1efd7c76b88dedb48c79f77b73981cde23a9b74c/Ammo.csv) 的弹速、空气阻力、寿命与击退。重力统一为 0.0245 格/刻²，M320 榴弹采用同样的值，RPG-7 火箭弹重力为 0。发射器的弹道只改重力，保留爆炸击退与其他参数。

12g 弹丸寿命为 0.8 秒。按平射中心轨迹估算，DB-2 能飞约 99.8 格，已覆盖 48 格的第四段。工作簿更新了霰弹枪命中估算和裸枪移速分析。重量、开镜时间、跑射延迟和移动参数与 1.4 一致。

## 弹道更新方式

M4A1 的初速填 960，按 20 刻每秒、倍率 1 计算，第一刻飞行 48 格。12g 初速为 180，每刻初速 9 格。工作簿「开镜与跑射」页列出每把枪的弹道和裸枪机动性。

**全局设置影响所有枪包。** 上面的整套更新命令只修改枪包。请在实际生效的 `config/tacz-common.toml` 的 `[ammo]` 下确认 `GlobalBulletSpeedModifier = 1.0`。也可以在命令中显式传入 `--config` 一起更新。若保留默认倍率 2.0，初速将是表中数值的两倍。

只同步弹道、寿命、击退和全局倍率时，使用以下命令。两种 profile 在此模式下均保留所有弹丸数、射击模式、伤害、开镜时间和散布。要同时应用整套平衡版，可移除 `--ballistics-only`。

```powershell
$pack = 'D:\Minecraft\versions\涟漪之篇\tacz\tacz_default_gun'
$config = 'D:\Minecraft\versions\涟漪之篇\config\tacz-common.toml'
python update.py $pack --profile ripple --ballistics-only --config $config --diff
python update.py $pack --profile ripple --ballistics-only --config $config --apply
```

## 1.3 穿甲与爆头

穿甲按枪种与弹药匹配 [Ammo.csv](https://github.com/13ethovn/Ammo/blob/1efd7c76b88dedb48c79f77b73981cde23a9b74c/Ammo.csv) 的 68 条模板。更新器覆盖原枪包的穿甲与爆头模式偏移。四段躯干伤害、射速和弹丸规则与 1.2 相同。工作簿「穿甲与爆头」上半部分保留旧模板，下半部分按本版 76 个模式分别计算。

| 分类 | 半自动爆头 | 全自动爆头 | 本版映射 |
| --- | ---: | ---: | --- |
| BR | 1.7 | 1.6 | FN FAL、G3、SCAR-H、战术 SKS、SPR-15 |
| EBR | 1.8 | 1.7 | MK14、春田 1873 |
| DMR | 1.9 | 1.8 | M700。全自动值供新枪包参考 |
| 轻机枪 | 1.5 | 1.5 | M249、RPK、M134 |
| 通用机枪 | 1.6 | 1.6 | FN EVOLYS |

表中倍率只对相应的已有模式生效。SPR-15 二连发按 1.6，半自动按 1.7。FN EVOLYS 使用通用机枪 .308 的 70% 穿甲，M134 继续用轻机枪 .308 的 65%。其余类别继承旧模板的爆头倍率。12g 霰弹为 1.2，工作簿已重算含头部的击杀概率及距离。

## 1.2 更新

- M16A4 在三连发和半自动之后加入全自动。参考 [Colt M16A4 规格表第 2 页](https://media.shootingsportsmedia.com/downloads/colt-2020-m16-specsheet-rnd3-web.pdf#page=2)，R0901 支持半自动和全自动，R0905 支持半自动和三连发。[美军制式 M16A4](https://cpeground.army.mil/Equipment/Equipment-Portfolio/PM-SL-Portfolio/M16A4-Rifle/) 使用半自动和三连发。游戏中合并两款的射击模式，全自动选用 765 RPM，伤害与三连发相同。
- SPR-15 半自动保持 420 RPM，四段伤害偏移从 +1.8 改为 +2.8。第二段三发共 40.5，理论 TTK 从 429 ms 降到 286 ms。二连发不变。

下表按 40 HP、无甲躯干全中计算。点射的 RPM 为组内射速，组周期指相邻两组首发之间的时间。DPS 按完整组周期折算，半自动按连续点击达到射速上限估算。

| 枪械与模式 | RPM | 组周期 ms | 四段整发伤害 | 四段击杀发数 | 首段 TTK ms | 首段 DPS |
| --- | ---: | ---: | --- | --- | ---: | ---: |
| 战术 SKS 半自动 | 450 | — | 15.50 / 13.91 / 12.28 / 10.54 | 3 / 3 / 4 / 4 | 267 | 116.25 |
| SPR-15 半自动 | 420 | — | 14.60 / 13.50 / 12.38 / 11.18 | 3 / 3 / 4 / 4 | 286 | 102.20 |
| SPR-15 二连发 | 750 | 210 | 11.80 / 10.70 / 9.58 / 8.38 | 4 / 4 / 5 / 5 | 290 | 112.38 |
| M16A4 三连发 | 937 | 240 | 9.10 / 8.26 / 7.38 / 6.46 | 5 / 5 / 6 / 7 | 304 | 113.75 |
| M16A4 半自动 | 450 | — | 11.10 / 10.26 / 9.38 / 8.46 | 4 / 4 / 5 / 5 | 400 | 83.25 |
| M16A4 全自动 | 765 | — | 9.10 / 8.26 / 7.38 / 6.46 | 5 / 5 / 6 / 7 | 314 | 116.03 |

SKS 和 SPR-15 沿用 50 / 75 / 100 格分界，M16A4 沿用 40 / 60 / 80 格。SPR-15 仍支持按住连续点射，M16A4 的三连发每组需要重新点击。工作簿「半自动与点射」页列出了改动前后的差异。发数指达到击杀门槛的命中数，打完整组的实际耗弹可能更多。

## 范围

- 45 把常规枪械均已纳入平衡版。新增模板和模式参考值不会自动添加枪械或切换射击模式。
- 其他枪包、合成表、附件、后坐力曲线、动画、枪机以及 Lua 文件保持各包原状。已有模式若未单独定伤害，继承该枪基础曲线。
- M107 半自动 135 RPM。M95 首段 108，分界 100 / 200 / 300 格。两把 .50 BMG 的基础爆头倍率均为 2。M249、FN EVOLYS 的开镜耗时分别为 245、225 ms。
- 表格记录本次发布的快照。改动工作簿不会改写 CSV，编辑 CSV 也不会自动刷新工作簿或重跑散布模拟。自定义数据可另存一份，用 `--csv 路径` 指定。只想更新部分枪时，保留完整表头和目标枪对应行即可。

## CSV 与 TaCZ 字段

表内数字用小数点，时间用秒，射速用 RPM，分界用格。模式名使用 TaCZ 的内部名称。

| 列 | 写入规则 |
| --- | --- |
| `id`、`ammo` | 对应 `<id>_data.json` 和目标的弹药 ID，后者只用于校验 |
| `fire_mode`、`rpm` | 用竖线分隔启用模式。rpm 是配置基础值，实际模式射速还要加上该模式偏移 |
| `bullet_amount` | 仅 general 写入 `bullet.bullet_amount` |
| `speed`、`gravity`、`friction` | 写入 `bullet` 同名字段，清零启用模式已有的 `speed` 偏移。1.2、1.3 旧表保留目标弹道，仅支持整套更新且不传 `--config` |
| `life`、`knockback` | 写入 `bullet.life`（秒）与 `bullet.knockback`，清零启用模式的击退偏移。1.4 表头继续保留目标寿命和击退 |
| `weight` | 千克。留空或使用 1.5 及更早的表时保留目标值。仅更新弹道时忽略 |
| `m320`、`rpg7` 行 | 仅填 ID、弹药、重力、重量、开镜时间和跑射延迟。若目标包缺少对应发射器，可从自定义 CSV 删除该行 |
| `distance1…3`、`damage1…4` | 整发基础伤害写入 `bullet.damage`，同时重建 `bullet.extra_damage.damage_adjust` 四段，第四段范围为 `infinite` |
| `armor_ignore`、`head_shot_multiplier` | 写入 `bullet.extra_damage` 的基础值。对已启用模式，穿甲和爆头未指定偏移时按零处理，清除原有同名加算 |
| `auto.head_shot_multiplier`、`burst.head_shot_multiplier` | 在基础倍率上加算。BR、EBR 和 DMR 的全自动填写 -0.1。1.2 表头也可读取，缺少这两列时偏移为零 |
| `auto.damage`、`semi.damage`、`burst.damage`、`auto.rpm`、`semi.rpm` | 加算到四段伤害或基础 RPM 的偏移，映射到 `fire_mode_adjust`。启用模式填 0 可清除旧偏移 |
| `burst.count`、`burst.bpm`、`burst.min_interval`、`burst.continuous_shoot` | 映射到 `burst_data`，依次为组内发数、组内 RPM、两组首发最小间隔、是否可持续点射（0 或 1） |
| `aim_time`、`sprint_time` | 开镜时间与跑射延迟上限，单位为秒。留空保留目标值。1.6 及更早的表不改跑射延迟 |
| `stand`、`move`、`sneak`、`lie`、`aim` | 五种状态的 `inaccuracy`。空白保留原值 |
| 其他 `burst.*` | 开镜、其他姿态散布和穿甲的模式加算。SPAS-12 的 semi 表示泵动，burst 由原脚本实现半自动 |

P90 仅开放全自动和半自动，原五连发参数即使保留在未启用的配置块中也不会作为可选模式出现。B93R 调为三连发。脚本保留未覆盖的字段及替换区域外的注释。

## 验证

```shell
python -m unittest -v
```

本版还在原版模组内置包、涟漪之篇原始包和已套用旧模板的副本上执行过预检、写入和第二次运行检查。没有随项目分发原枪包。表内数据为理论值和模拟结果，尚未在游戏中逐枪实测。
