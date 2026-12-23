# 默认枪包的重量与移速

按 TaCZ 1.1.8-hotfix 计算，涟漪之篇 0.2.57 存档的 `WeightSpeedMultiplier` 为 0.015。各列速度为无配件、无其他属性修正时，相对于空手基础移速的百分比。表中使用内置包重量，涟漪之篇只有永恒 .50 Z 例外。

主手持枪时，重量按公斤从基础移速中每公斤扣除 1.5%。然后乘以当前状态倍率。换弹优先，其次是开镜，再其次是普通持枪。换弹和开镜不叠加。只有持枪基础重量参与下表估算，实际游戏使用配件修正后的值。

现实重量为千克，点击数值查看来源。优先列空枪，带镜、满载、不同型号及系统重量在备注中说明。对缺少唯一原型的游戏改型不估重。

|枪械|默认 kg|现实参考 kg|持枪|开镜移动|换弹移动|称重条件与差异|
|---|---:|---:|---:|---:|---:|---|
|HK416|3.4|[3.12–3.85](https://en.wikipedia.org/wiki/Heckler_%26_Koch_HK416)|94.90%|80.67%|85.41%|A5 无弹匣，多种枪管。游戏为 D 型，仅比较量级|
|QBZ-95 长弓|3.5|[3.40](https://en.wikipedia.org/wiki/QBZ-95)|94.75%|75.80%|85.28%|以普通 95 式为参照，长弓为游戏改型|
|81-1 式|3.5|[3.40](https://en.wikipedia.org/wiki/Type_81_assault_rifle)|94.75%|75.80%|85.28%|81 式步枪空枪，折托型可能有差异|
|QBZ-191|3.1|[3.10](https://en.wikipedia.org/wiki/QBZ-191)|95.35%|76.28%|85.82%|含空弹匣，吻合|
|G36K|3.3|[3.00](https://s3.amazonaws.com/hk-manuals/files/Military/G36/G36E_G36K_Rifles_and_MG36_Machine_Gun_Instruction_Manual.pdf#page=22)|95.05%|80.79%|85.55%|无弹匣，30 发满载为 3.70，游戏值居中|
|M4A1|3.5|[3.46](https://cpeground.army.mil/Equipment/Equipment-Portfolio/PM-SL-Portfolio/M4A1-Carbine/)|94.75%|80.54%|85.28%|美军口径含背带和满弹匣，接近游戏值|
|M16A4|3.6|[3.40](https://en.wikipedia.org/wiki/M16_rifle)|94.60%|75.68%|85.14%|空枪，满载含背带约 4.00|
|SCAR-L|3.5|[3.40–3.60](https://fnherstal.com/app/uploads/sites/2/technical-data-fn-scar-l-mk2-2.pdf#page=1)|94.75%|80.54%|85.28%|MK2 无弹匣，视长度而定|
|M16A1|3.6|[2.89](https://en.wikipedia.org/wiki/M16_rifle)|94.60%|75.68%|94.60%|空枪，游戏偏重|
|AKM|3.5|[3.30](https://en.wikipedia.org/wiki/AKM)|94.75%|75.80%|80.54%|按 AKM 比较，游戏略重|
|AUG|3.1|[3.20–3.60](https://en.wikipedia.org/wiki/Steyr_AUG)|95.35%|61.98%|85.82%|15 至 20 英寸型，游戏接近短型|
|SPR-15|3.2|—|95.20%|47.60%|85.68%|游戏特定改型，未找到唯一对应的实枪|
|FN FAL|4.7|[4.25](https://en.wikipedia.org/wiki/FN_FAL)|92.95%|74.36%|79.01%|标准 FAL，其他型号更重|
|战术 SKS|3.85|[3.85](https://en.wikipedia.org/wiki/SKS)|94.23%|75.38%|84.80%|与普通 SKS 相符，战术改件重量另计|
|SCAR-H|4.6|[3.70–3.90](https://fnherstal.com/app/uploads/Technical-Data_fnscar-H.pdf#page=1)|93.10%|74.48%|83.79%|MK2 含空匣，游戏比标准型重约 0.7|
|G3|4.3|[4.38](https://en.wikipedia.org/wiki/Heckler_%26_Koch_G3)|93.55%|74.84%|84.20%|G3A3，接近|
|MK14 EBR|5.1|[5.10](https://en.wikipedia.org/wiki/Mk_14_Enhanced_Battle_Rifle)|92.35%|78.50%|83.12%|Mk 14 EBR，吻合|
|Vector .45|3|[3.47](https://store.kriss-usa.com/download/KRISS_VECTOR_G2/2022_KV_G2_SMG_DS.pdf#page=1)|95.50%|85.95%|95.50%|第二代 .45 SMG 空枪，游戏较轻|
|UMP45|2.65|[2.50–2.65](https://en.wikipedia.org/wiki/Heckler_%26_Koch_UMP)|96.03%|86.42%|96.03%|无匣至含空匣，游戏取含空匣值|
|P90|2.5|[2.60](https://en.wikipedia.org/wiki/FN_P90)|96.25%|77.00%|96.25%|P90 标准型，接近|
|UZI|4|[3.50](https://en.wikipedia.org/wiki/Uzi)|94.00%|79.90%|94.00%|全尺寸 Uzi，游戏较重|
|MP5A5|2.5|[2.90](https://hk-usa.com/wp-content/uploads/2025/08/MP5-LE-Brochure.pdf#page=3)|96.25%|86.63%|96.25%|HK 伸缩托 MP5 无匣，具体批次有差异|
|M1911|1.2|[1.10](https://en.wikipedia.org/wiki/M1911_pistol)|98.20%|98.20%|108.02%|含空匣，接近|
|CZ 75|1.1|[1.12](https://en.wikipedia.org/wiki/CZ_75)|98.35%|98.35%|108.19%|普通 CZ 75 参照，接近|
|Glock 17|1|[0.705](https://us.glock.com/en/products/law-enforcement/pistols/g17)|98.50%|98.50%|108.35%|含空匣，满载 0.915，游戏更接近满载|
|B93R|1.5|[1.17](https://en.wikipedia.org/wiki/Beretta_93R)|97.75%|97.75%|107.53%|空枪，游戏偏重|
|永恒 .50 Z|1.65|—|97.53%|97.53%|97.53%|周年纪念款。整合包省略重量，按 0 处理|
|P320|1.2|[0.89](https://www.all4shooters.com/en/shooting/pistols/sig-sauer-p320-in-45-acp-test/)|98.20%|98.20%|108.02%|全尺寸 .45 ACP 实测，游戏偏重|
|沙鹰 .50|2|[2.00](https://en.wikipedia.org/wiki/Desert_Eagle)|97.00%|87.30%|97.00%|Mark XIX，接近|
|黄金沙鹰 .357|2|[1.77–2.00](https://en.wikipedia.org/wiki/Desert_Eagle)|97.00%|87.30%|97.00%|.357 的 Mark VII 与 Mark XIX 重量不同|
|DB-2 杜林人|2.1|—|96.85%|96.85%|111.38%|虚构短双管，缺少唯一参照|
|M870|3.2|[3.20–3.60](https://en.wikipedia.org/wiki/Remington_Model_870)|95.20%|76.16%|95.20%|型号差异较大，落在区间内|
|M1014|3.8|[3.82](https://en.wikipedia.org/wiki/Benelli_M4)|94.30%|75.44%|94.30%|Benelli M4，接近|
|DB-4 乌萨斯|3.2|—|95.20%|95.20%|104.72%|虚构长双管，缺少唯一参照|
|AA12|5.2|[5.20](https://en.wikipedia.org/wiki/Atchisson_AA-12)|92.20%|73.76%|73.76%|不含弹鼓，吻合|
|SPAS-12|4.6|[4.40](https://en.wikipedia.org/wiki/Franchi_SPAS-12)|93.10%|74.48%|93.10%|标准型，接近|
|RPK|4.5|[4.80](https://en.wikipedia.org/wiki/RPK)|93.25%|74.60%|93.25%|7.62 型，游戏略轻|
|FN EVOLYS|5.5|[6.30](https://fnherstal.com/app/uploads/technical-data-fn-evolys-762-1.pdf#page=1)|91.75%|68.81%|73.40%|按 7.62 型，游戏值恰好对应 5.56 型|
|M134|15.5|[27–30](https://dillonaero.com/wp-content/uploads/2022/07/M134D-Standard-7.62x51mm-Data-Sheet.pdf#page=2)|76.75%|38.38%|61.40%|M134D 固定式及乘员操作系统，计重范围不同|
|M249|8|[7.50](https://en.wikipedia.org/wiki/M249_light_machine_gun)|88.00%|66.00%|70.40%|空枪，游戏略重|
|春田 1873|3.5|[4.08](https://www.guns.com/news/reviews/time-traveler-uberti-1873-springfield-trapdoor-rifle)|94.75%|47.38%|108.96%|Uberti 全长复刻枪，仅作参照|
|M700|6.5|[4.08](https://gravelagency.com/images/catalogues/2018-Remington-Catalog.pdf#page=100)|90.25%|45.13%|72.20%|.30-06 Long Range 参照，游戏重型配置未知|
|M95|10.7|[10.70](https://barrett.net/products/firearms/model-95/)|83.95%|50.37%|67.16%|厂商规格，吻合|
|M107|10.5|[12.93](https://cpeground.army.mil/Equipment/Equipment-Portfolio/PM-SL-Portfolio/M107-Semi-Automatic-Long-Range-Sniper-Rifle/)|84.25%|29.49%|67.40%|美军空枪带镜，游戏比该配置轻 2.43|
|AWM|6.9|[6.90](https://en.wikipedia.org/wiki/Accuracy_International_AWM)|89.65%|53.79%|71.72%|按 AWM 参照，吻合|
|M320|3.6|[3.18](https://rdl.train.army.mil/catalog-ws/view/100.ATSC/A68088B6-C4DB-4843-B953-DF523C724AEE-1308745416792/tm3_22x31.pdf#page=13)|94.60%|85.14%|94.60%|含枪托，无托约 2.27|
|RPG-7|6.3|[6.30](https://en.wikipedia.org/wiki/RPG-7)|90.55%|67.91%|72.44%|不带光学瞄具，吻合|

涟漪之篇的永恒 .50 Z 没有配置重量或额外移速，按零重量和零额外修正计算，三个状态均为 100%。EVOLYS 的 [5.56 型](https://fnherstal.com/app/uploads/technical-data-fn-evolys-556.pdf#page=1) 为 5.5 kg，默认包采用的是 7.62 弹。

在这一版本，`LivingEntitySpeedModifier` 对重量使用 `MULTIPLY_BASE`，对状态使用 `MULTIPLY_TOTAL`。配件可以更改重量。若配件直接修改 `movement_speed`，还需核对 `MoveSpeed.of` 的合并和非负截断。默认包的 98 个附件数据文件中未发现此字段。开镜耗时和跑射延迟不参与这个公式。
