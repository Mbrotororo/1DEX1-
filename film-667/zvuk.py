"""Звуки фильма: каждый собран только из звуков Minecraft.

zvuk.py папка [имя…]   — собрать звуки в wav; без имён собирает все.
Сами звуки игры в git не кладём: недостающие скрипт докачивает с серверов Mojang в MC_SOUNDS (или в папку «игра» рядом с выходом)."""
import json
import os
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(HERE, "..", "minecraft-film", "minecraft_assets", "sounds")
META = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
HP, FB, MG = "entity/player/attack/", "fireworks/", "mob/warden/"

# слой: (звук, через сколько секунд, высота, громкость[, обрезать до, с[, оставить ниже, Гц[, оставить выше, Гц]]]); None — не трогать
CASE = [("block/chain/step1", .46, 2.0, .10), ("block/chain/step4", .60, 2.2, .06)]          # гильза
PISTOL = [("random/explode2", 0, 2.3, .85, .20), (FB + "blast1", 0, .95, .95, .30), ("tile/piston/out", .004, 2.0, .38, .16), (FB + "blast_far1", .03, .80, .34, 1.1), ("block/iron_trapdoor/close1", .06, 2.3, .24, .12)]
BOOM = [("random/explode1", 0, 1.25, 1., 1.3), (FB + "largeblast1", 0, .72, .95, .9), ("item/mace/smash_ground_heavy", 0, 1.35, .55, .8), (FB + "largeblast_far1", .05, .66, .40)]
S = {
    # оружие
    "пистолет": PISTOL + CASE,
    "пистолет с крестом": PISTOL + CASE + [("block/amethyst/resonate2", .01, 1.5, .55), ("item/trident/return1", .02, 1.6, .30, .7)],
    "фиолетовый пистолет Джони": [(n, t, p * .86, *q) for n, t, p, *q in PISTOL] + CASE + [("block/amethyst/shimmer", .02, .8, .5, 1.4)],
    "дробовик Магистра": BOOM + [("block/iron_trapdoor/open1", .62, 1.35, .42), ("block/iron_trapdoor/close2", .82, 1.15, .50), ("block/chain/step2", 1.02, 1.6, .16)],
    "четыре ствола Повара": [(n, t + d, p * k, g * .62, *q) for d, k in ((0, 1.), (.022, .93), (.045, 1.07), (.07, .88)) for n, t, p, g, *q in BOOM] + [("item/trident/thunder1", .02, .9, .35, 2.6)],
    "дробовик Учителя": [(n, t, p * 1.14, *q) for n, t, p, *q in BOOM] + [("tile/piston/in", .52, 1.7, .40, .20), ("block/iron_trapdoor/open3", .53, 1.9, .28), ("tile/piston/out", .76, 1.9, .42, .20), ("block/iron_trapdoor/close3", .78, 1.8, .36), ("block/chain/step3", .98, 1.7, .14)],
    "зарядить патроны": [(n, .42 * i + d, p, g) for i in range(3) for n, d, p, g in (("item/crossbow/loading_middle1", 0, 1.5, .55), ("block/iron_trapdoor/close4", .11, 2.1, .28))] + [("block/iron_trapdoor/close1", 1.45, 1.1, .6)],
    "нет патронов": [("random/click", 0, 1.8, .7), ("block/iron_trapdoor/close2", .01, 2.6, .22, .1), ("random/click", .38, 1.8, .7), ("block/iron_trapdoor/close2", .39, 2.6, .22, .1)],
    "божий меч": [(HP + "sweep1", 0, .62, 1.), (HP + "sweep4", .03, .8, .6), ("item/trident/throw1", 0, .7, .55), ("block/beacon/power1", .02, 1.35, .45, 1.8), ("block/amethyst/resonate3", .08, .9, .6)],
    "меч рубит": [(HP + "sweep2", 0, .9, .7), (HP + "crit1", .13, .8, .9), ("block/honeyblock/break1", .13, .75, .9), ("mob/zombie/woodbreak", .14, 1.6, .22, .3), ("liquid/splash", .24, 1.5, .16, .7)],
    "щит держит удар": [("item/shield/block1", 0, .82, 1.), ("random/anvil_land", 0, 1.3, .30, .9), ("item/mace/smash_ground1", 0, .9, .55)],
    # демоны
    "Хозяин рядом": [(MG + f"heartbeat_{i % 4 + 1}", .85 * i, .85, .9) for i in range(4)] + [("ambient/cave/cave13", .1, .8, .45, 3.6), (MG + "sniff_2", 1.7, .75, .5)],
    "шаги Хозяина": [(MG + f"step_{i % 4 + 1}", .72 * i, .72, 1.) for i in range(4)] + [("item/mace/smash_ground2", .72 * i, .7, .30, .5) for i in range(4)],
    "Хозяин кричит": [(MG + "roar_1", 0, .82, 1.), ("mob/enderdragon/growl2", .1, .62, .7), ("block/sculk_shrieker/shriek2", .15, .8, .4)],
    "Бык ревёт": [("mob/ravager/roar1", 0, .78, 1.), ("mob/enderdragon/growl1", .05, .75, .4)],
    "Шип стрекочет": [(f"block/sculk_sensor/sculk_clicking{i % 6 + 1}", .21 * i, 1.35 + .1 * (i % 3), .6) for i in range(9)] + [("mob/spider/say2", .5, 1.4, .8), ("mob/phantom/idle3", 1.2, 1.3, .4)],
    "Обломок бьёт": [("item/mace/smash_ground_heavy", 0, .8, 1.), ("block/heavy_core/break1", 0, .6, .8), ("dig/stone3", .05, .6, .8), ("random/explode3", 0, .8, .3, .7)],
    "демон стал пеплом": [("random/fizz", 0, .55, .5), ("dig/sand2", .05, .6, .9), ("dig/sand4", .22, .5, .8), ("enchant/soulspeed/soulspeed3", .1, .7, .8), ("block/sculk_catalyst/break3", .1, .6, .6)],
    "искажённые идут": [(f"mob/zombie/step{i % 5 + 1}", .23 * i, .8 + .06 * (i % 4), .6) for i in range(13)] + [("mob/endermen/idle2", .4, .6, .6), ("mob/zombie/say2", 1.3, .6, .4)],
    # места
    "звонит телефон": [("note/bell", .045 * i + 1.7 * k, 1.55 if i % 2 else 1.95, .42, .25) for k in range(2) for i in range(20)],
    "гудки": [("note/bit", 1.1 * i, .8, .5, .5) for i in range(3)],
    "сняли трубку": [("block/iron_trapdoor/open2", 0, 2.4, .35, .15), ("random/click", .05, .9, .6), ("item/armor/equip_generic1", .06, 1.3, .5)],
    "решётка вентиляции упала": [("block/iron_door/open1", 0, .8, .6), ("block/iron/break1", .55, .8, .9), ("random/anvil_land", .55, 1.7, .28, .5), ("block/chain/break2", .82, 1.2, .5)],
    "свет погас": [("block/copper_bulb/toggle", 0, .7, .9), ("block/beacon/deactivate", 0, .85, .8), ("random/fizz", .02, 1.6, .16, .3)],
    "свет загорелся": [("block/copper_bulb/toggle", 0, 1.1, .9), ("block/beacon/activate", 0, 1.2, .55, 1.8)],
    "лампы лопаются": [(f"random/glass{i % 3 + 1}", d, p, .7) for i, (d, p) in enumerate(((0, 1.1), (.13, 1.4), (.21, 1.), (.40, 1.5), (.47, 1.2), (.7, 1.35)))] + [("random/fizz", .1, 1.7, .2, .5)],
    "лифт приехал": [("note/bell", 0, 1.33, .9), ("block/iron_door/open2", .65, .7, .8), ("minecart/base", .5, .5, .22, 1.3)],
    "стену проломили": [("random/explode4", 0, .8, 1.), ("item/mace/smash_ground_heavy", 0, .7, .9)] + [(f"dig/stone{i % 4 + 1}", .1 + .11 * i, .6 + .09 * i, .7) for i in range(7)],
    "гроза": [("ambient/weather/rain3", 0, 1., .5, 4.), ("ambient/weather/rain5", 1.6, 1., .5, 2.6), ("ambient/weather/thunder2", .5, .9, .95, 3.6)],
    "сломал печенье": [("random/break", 0, 1.6, .5, .12), ("dig/gravel2", .01, 1.9, .5, .2), ("random/eat2", .75, 1., .7), ("random/eat3", 1.0, 1.05, .7)],
    "стукнулись кулаками": [(HP + "weak1", 0, .9, .9), ("dig/cloth2", 0, .8, .8), ("damage/hit2", 0, 1.3, .22, .2)],
    "папка": [("item/book/open_flip1", 0, .9, 1.), ("item/book/open_flip3", .45, 1.1, .8), ("item/book/close_put1", 1.0, .9, .9)],
    "огонь": [("fire/ignite", 0, .9, .8), ("fire/fire", .1, 1., .9, 2.8)],
}


CV, W_, AM = "ambient/cave/cave", "ambient/weather/", "ambient/nether/"
S.update({
    # сцена 1: звонок
    "гудок": [("note/bit", 0, .8, .7, .8), ("note/bit", .02, .8, .5, .7)],
    "скрежет в трубе": [("block/iron_door/open3", 0, .42, .8, 1.6, 1400), ("mob/creaking/creaking_step2", .25, .5, .5, 1.2, 1600), ("block/iron_trapdoor/open2", .8, .45, .5, .8, 1200)],
    "лампа трещит": [("block/campfire/crackle2", 0, 1.9, .6, .5, None, 900), ("random/fizz", .02, 2.2, .20, .25), ("block/campfire/crackle4", .28, 2.1, .5, .5, None, 900)],
    "сердце": [(MG + "heartbeat_1", 0, 1.05, 1.), (MG + "heartbeat_2", .02, .7, .5)],
    "проигрыватель": [("note/harp", d, p, .55, 1.6, 2600) for d, p in ((0, .749), (.55, .891), (1.1, 1.122), (1.65, .891), (2.2, .667), (2.75, .841), (3.3, 1.), (3.85, .841), (4.4, .594), (4.95, .749), (5.5, .891), (6.05, 1.189), (6.6, 1.122), (7.15, .891))] + [("block/campfire/crackle1", .3, 1.6, .10, 2., None, 1500), ("block/campfire/crackle3", 3.2, 1.6, .10, 2., None, 1500), ("block/campfire/crackle5", 5.6, 1.6, .10, 2., None, 1500)],
    "коготь по металлу": [("item/axe/scrape1", 0, .75, .9), ("block/grindstone/grindstone2", 0, 1.6, .28, .5, None, 1200), ("item/trident/pierce1", 0, 1.7, .25, .4)],
    "решётка сорвана": [("block/iron/break1", 0, .7, 1.), ("mob/zombie/metal1", 0, .7, .8), ("block/iron_door/open2", .05, .8, .6), ("block/chain/break1", .12, .9, .5)],
    "решётка упала": [("block/iron/break1", 0, .85, .9), ("random/anvil_land", 0, 1.7, .32, .7), ("block/iron_trapdoor/close3", .22, 1.1, .6), ("block/iron_trapdoor/close1", .38, 1.3, .35)],
    "глаза открылись": [("block/respawn_anchor/charge2", 0, .6, .6, 1.6), ("block/amethyst/resonate1", 0, .5, .7), (CV + "13", 0, 1.2, .4, 1.8), (MG + "sonic_charge1", 0, .7, .35, .9)],
    "крик": [("mob/ghast/scream2", 0, 1.35, .9, .62), ("mob/vex/charge2", .02, 1.1, .4, .6), ("entity/player/hurt/drown1", 0, 1.2, .3, .4)],
    "телефон упал": [("dig/wood2", 0, 1.5, .7), ("random/click", 0, .8, .5), ("dig/wood3", .20, 1.8, .4), ("random/click", .21, 1., .3), ("dig/wood1", .33, 2., .2)],
    "коготь по стеклу": [("block/amethyst/step4", .12 * i, 1.7 - .1 * i, .4, .4) for i in range(4)] + [("item/axe/scrape2", 0, 1.7, .5, .7, None, 1500), ("block/grindstone/grindstone1", 0, 2.1, .22, .6, None, 2500)],
    "экран треснул": [("random/glass2", 0, 1.5, .9), ("block/amethyst_cluster/break2", 0, 1.4, .5)],
    "экран погас": [("block/beacon/deactivate", 0, 1.5, .6, .9), ("random/fizz", 0, 2., .2, .2), ("block/copper_bulb/toggle", 0, .8, .7)],
    "название": [("item/mace/smash_ground_heavy", 0, .55, 1.), (W_ + "thunder1", 0, .7, .7, 3.4), ("block/bell/bell_use01", 0, .5, .55), (CV + "14", .2, .7, .5, 3.)],
    # погода и гул мест: крутятся по кругу
    "дождь": [(W_ + "rain3", 0, 1., .8), (W_ + "rain5", .7, .9, .7), (W_ + "rain7", 2.0, 1.05, .7), (W_ + "rain1", 3.4, .95, .7), (W_ + "rain4", 4.6, 1., .7)],
    "гром далеко": [(W_ + "thunder2", 0, .7, 1., 4.5, 420), (W_ + "thunder3", .5, .6, .6, 4., 300)],
    "гром": [(W_ + "thunder1", 0, .95, 1., 4.), ("item/trident/thunder1", 0, .8, .6, 2.6), ("random/explode1", 0, .6, .4, 1.2)],
    "ветер": [("item/elytra/elytra_loop", 0, .5, .8, None, 900), (AM + "soulsand_valley/wind1", 0, .8, .35, None, 1500)],
    "утро": [("mob/allay/idle_without_item1", 1.4, 1.9, .10, 1.2, None, 1200), ("mob/bat/idle2", 3.1, 1.0, .05, .5, None, 1500), ("mob/allay/idle_without_item3", 5.7, 2.0, .09, 1.2, None, 1200), ("item/elytra/elytra_loop", 0, .42, .5, 9., 600)],
    "квартира гул": [("block/beacon/ambient", 0, .5, .8, None, 240), ("block/conduit/ambient", 0, .5, .4, None, 200)],
    "офис гул": [("block/beacon/ambient", 0, .62, .8, None, 330), ("minecart/base", 0, .4, .25, None, 220)],
    "архив гул": [("block/beacon/ambient", 0, .4, .8, None, 220), (AM + "basalt_deltas/ambience", 0, .7, .45, 12., 340)],
    "кухня гул": [("fire/fire", 0, .7, .7, None, 900), ("block/campfire/crackle1", .5, .9, .4), ("block/campfire/crackle4", 1.7, 1., .35)],
    "зал гул": [("minecart/base", 0, .5, .5, None, 260), ("block/beacon/ambient", 0, .8, .4, None, 300)],
    "телевизор": [("minecart/inside", 0, 1.6, .20, None, 2400, 700), ("mob/villager/idle1", .2, 1.2, .22, .6, 2200, 500), ("mob/villager/idle3", 1.2, 1.3, .20, .6, 2200, 500), ("mob/villager/haggle2", 2.2, 1.2, .20, .7, 2200, 500)],
    "лифт едет": [("minecart/base", 0, .7, .9, None, 700), ("block/beacon/ambient", 0, .9, .5, None, 400), ("tile/piston/out", .0, .5, .4, .4)],
    "город гаснет": [("block/beacon/deactivate", .5 * i, .9 - .07 * i, .9) for i in range(6)] + [("block/copper_bulb/toggle", .5 * i, .6, .6) for i in range(6)] + [(W_ + "thunder1", 0, .5, .4, 3.2, 200)],
    "сирена": [("note/flute", .42 * i, .94 if i % 2 else 1.26, .55, .46, 1800) for i in range(8)] + [("note/didgeridoo", .42 * i, 1.5 if i % 2 else 2., .25, .46, 1600) for i in range(8)],
    "рация": [("random/click", 0, 1.6, .7), ("random/fizz", .02, 1.5, .28, .25, 3400, 700), ("note/bit", .05, 1.8, .25, .10)],
    "заставка новостей": [("note/xylobone", .13 * i, p, .6) for i, p in enumerate((1., 1.26, 1.5, 1.26, 1.5, 2.))] + [("note/pling", .78, 1., .6), ("note/bass", 0, 1., .5), ("note/bass", .78, 1.5, .6)],
    "помехи": [("random/fizz", 0, .8, .8, .8, None, 900), ("random/fizz", .3, 1.2, .6, .5, None, 900), ("block/campfire/crackle2", 0, 1.7, .5, .8, None, 900)],
    "свет трещит": [("block/campfire/crackle2", 0, 1.7, .7, .6, None, 700), ("random/fizz", .1, 1.9, .25, .3), ("block/copper_bulb/toggle", .3, .8, .6), ("block/campfire/crackle5", .5, 1.8, .6, .5, None, 700), ("block/copper_bulb/toggle", .8, .7, .5)],
    # шаги, тела, вещи
    "шаг": [("step/stone2", 0, .95, .9, .22), ("dig/cloth1", 0, 1.5, .16, .10)],
    "шаг эхо": [("step/stone4", 0, .9, .9, .22), ("step/stone4", .13, .9, .26, .22, 1800), ("step/stone4", .27, .88, .13, .22, 1200)],
    "бег": [("step/stone5", 0, 1.05, 1., .2), ("dig/stone1", 0, 1.5, .22, .10)],
    "доспех": [("item/armor/equip_iron2", 0, .9, .7), ("item/armor/equip_chain4", .03, 1.1, .5)],
    "шаги в доспехе": [("mob/irongolem/walk1", 0, 1.1, .8, .3), ("item/armor/equip_chain1", .02, 1.2, .5, .3), ("step/stone3", 0, .7, .5, .2)],
    "дыхание в шлеме": [("mob/horse/breathe1", 0, .75, .55, 1.1, 900), ("mob/horse/breathe2", 1.6, .7, .5, 1.2, 800)],
    "капля": [("block/pointed_dripstone/drip_water5", 0, 1., .9), ("liquid/splash", .0, 2., .05, .1)],
    "игла щёлк": [("random/click", 0, 2., .35, .05), ("block/campfire/crackle3", .0, 2., .5, .3, None, 1200)],
    "Хозяин хватает": [(HP + "strong2", 0, .7, 1.), (MG + "attack_impact_1", 0, .9, .9), ("item/armor/equip_leather2", .02, .7, .6), (CV + "13", 0, 1.3, .3, 1.2)],
    "Джони белеет": [("block/sculk_catalyst/place1", 0, .7, .7), ("enchant/soulspeed/soulspeed5", 0, .6, .8), ("block/respawn_anchor/deplete1", .1, .7, .5, 1.5), ("block/amethyst/resonate4", .1, .55, .6)],
    "кафель сыплется": [("dig/stone2", 0, 1.4, .7), ("random/glass1", .08, .8, .35, .3), ("dig/stone4", .18, 1.7, .5), ("dig/gravel1", .3, 1.6, .5), ("dig/stone1", .46, 2., .3)],
    "упал на пол": [("damage/fallbig", 0, .8, .8), ("dig/cloth3", 0, .6, .9), ("item/armor/equip_leather1", .05, .8, .5)],
    "крестик жжёт": [("random/fizz", 0, .9, .7, 1.1), ("fire/ignite", 0, 1.3, .5), ("block/amethyst/resonate2", 0, 1.3, .7), ("mob/enderdragon/hit2", .05, .7, .5)],
    "поднял печенье": [("dig/gravel3", 0, 2., .30, .14), ("random/pop", .02, 1.5, .4)],
    "кулак сжал": [("item/armor/equip_leather4", 0, .8, .9), ("block/bone_block/step2", .06, 1.5, .3, .15)],
    "крестик на стол": [("dig/wood4", 0, 1.8, .7, .15), ("block/chain/step2", .02, 2.0, .5), ("block/chain/step5", .12, 2.2, .3)],
    "крестик звяк": [("block/chain/step3", 0, 1.9, .7), ("block/amethyst_cluster/place1", 0, 1.7, .22, .5)],
    "цепи": [("block/chain/break3", 0, .8, .8), ("block/chain/step1", .22, .8, .7), ("block/chain/step6", .5, .9, .5)],
    "бумага": [("item/book/open_flip2", 0, 1.15, .8), ("item/book/close_put2", .24, 1.5, .25, .2)],
    "глухой удар": [("item/mace/smash_ground1", 0, .5, 1., None, 500), ("random/explode2", 0, .5, .5, 1.3, 300), (MG + "step_2", 0, .6, .8)],
    "пыль сыплется": [("dig/sand1", 0, 1.2, .6), ("dig/gravel4", .12, 1.4, .4), ("dig/sand3", .3, 1.5, .4), ("step/sand2", .55, 1.5, .4)],
    "нож по доске": [("dig/wood2", .15 * i, 1.7, .8, .10) for i in range(5)] + [("item/axe/scrape3", .15 * i, 2.2, .14, .08) for i in range(5)],
    "коробка": [("item/bundle/insert2", 0, .8, .7), ("dig/wood1", .05, 1.3, .4, .2), ("item/book/close_put1", .1, .7, .6)],
    "дети бегут": [(f"step/wood{i % 6 + 1}", .105 * i + .02 * (i % 3), 1.2 + .07 * (i % 5), .6 * (1 - .03 * i), .2) for i in range(26)],
    "стук в дверь": [("dig/wood3", d, .75, .9, .25) for d in (0, .24, .48)] + [("mob/zombie/wood1", d, 1.2, .30, .25) for d in (0, .24, .48)],
    "трубка вниз": [("block/iron_trapdoor/close2", 0, 2.2, .4, .15), ("random/click", .02, .8, .7), ("note/bell", .05, 1.9, .12, .3)],
    "панель сдвинута": [("dig/stone1", 0, .5, .5, .5), ("block/grindstone/grindstone3", 0, .6, .5, 1.0, 1200), ("tile/piston/in", .1, .6, .7), ("block/iron_door/close1", .75, .8, .6)],
    "патрон в руке": [("block/chain/step2", 0, 2.1, .6), ("item/armor/equip_gold2", 0, 1.8, .4, .3)],
    "турникет": [("block/iron_trapdoor/open1", 0, 1.3, .6), ("block/chain/step4", .06, 1.4, .5), ("block/iron_trapdoor/close3", .26, 1.2, .6), ("note/bit", .02, 1.7, .22, .1)],
    "двери открылись": [("block/iron_door/open1", 0, .75, .9), ("tile/piston/in", 0, .8, .5), ("block/iron_door/open3", .35, .9, .6)],
    "пистолет взял": [("item/armor/equip_iron4", 0, 1.5, .5, .3), ("block/iron_trapdoor/close2", .10, 1.8, .5), ("random/click", .24, 1.4, .5)],
    "печенье хрустнуло": [("random/eat1", 0, .95, .9), ("dig/gravel2", .0, 1.9, .35, .15)],
    "дверь заперта": [("block/chest/close_locked", 0, .8, .9), ("block/chest/open_locked", .28, .8, .8), ("mob/zombie/metal2", 0, 1.5, .25, .3)],
    "крик мужской": [("mob/villager/hit2", 0, .8, .8), ("mob/vindication_illager/hurt2", 0, .9, .7), ("mob/ghast/moan3", .02, 1.5, .2, .5)],
    "стекло стены разбито": [("random/glass1", 0, .7, 1.), ("random/glass3", .03, .9, .9), ("random/glass2", .10, 1.2, .7), ("item/mace/smash_ground2", 0, 1., .6), ("random/glass1", .32, 1.6, .5), ("block/amethyst_cluster/break3", .45, 1.4, .4), ("random/glass2", .62, 1.8, .3)],
    "рука упала": [("dig/cloth4", 0, .8, .9), ("block/honeyblock/break2", 0, .8, .7), ("damage/fallsmall", 0, .9, .5)],
    "стул сломан": [("mob/zombie/woodbreak", 0, 1.1, 1.), ("dig/wood2", .08, .9, .8), ("dig/wood4", .25, 1.3, .5), ("random/break", 0, .9, .6)],
    "огнетушитель": [("random/fizz", .18 * i, .55, .8) for i in range(7)] + [("item/elytra/elytra_loop", 0, 1.8, .4, 1.4, None, 900)],
    "удар по голове": [("random/anvil_land", 0, 1.5, .6, .8), (HP + "strong1", 0, .8, .9), ("block/iron/break2", 0, .8, .7), ("block/bell/bell_use02", 0, 1.6, .20, .8)],
    "стол опрокинут": [("dig/wood1", 0, .6, 1.), ("item/mace/smash_ground1", .05, 1.1, .6), ("block/iron/break2", .1, 1.1, .4), ("random/glass3", .2, 1.4, .25), ("item/book/close_put1", .3, .8, .5)],
    "Обломок узнал": [("mob/ravager/idle3", 0, .6, .9), ("mob/ravager/stun1", .15, .65, .6), ("dig/stone3", .1, .5, .4)],
    "прыжок на стол": [("step/wood3", 0, .7, 1.), ("dig/wood2", 0, .8, .8, .25), ("item/armor/equip_leather3", 0, 1., .4)],
    "скольжение": [("item/brush/brushing_generic1", 0, .7, .8), ("item/brush/brushing_generic3", .5, .65, .8), ("item/brush/brushing_generic2", 1.0, .6, .8), ("minecart/base", 0, 1.2, .2)],
    "гильза": [("block/chain/step1", 0, 2., .6), ("block/chain/step4", .13, 2.2, .35), ("block/chain/step2", .22, 2.3, .2)],
    "кресло катится": [("minecart/base", 0, 1.3, .8), ("step/wood1", .2, 1.5, .2), ("block/grindstone/grindstone1", .1, 1.8, .10, 1.)],
    "рычаг дробовика": [("block/iron_trapdoor/open1", 0, 1.35, .8), ("tile/piston/in", 0, 1.9, .35, .15), ("block/iron_trapdoor/close2", .20, 1.15, .95), ("tile/piston/out", .2, 2., .35, .15), ("block/chain/step2", .42, 1.7, .25)],
    "нож по металлу": [("item/axe/scrape2", 0, .95, .9), ("item/trident/pierce2", 0, 1.3, .5), ("block/grindstone/grindstone2", 0, 1.4, .35, .7, None, 900)],
    "крест загорелся": [("fire/ignite", 0, .8, .7), ("block/beacon/power2", 0, 1.1, .8, 2.4), ("block/amethyst/resonate3", 0, 1., .9), ("item/trident/return2", 0, 1.3, .4)],
    "крест гудит": [("block/beacon/ambient", 0, 1.35, .8), ("block/amethyst/shimmer", .2, 1., .5)],
    "время замедлилось": [("block/beacon/deactivate", 0, .45, .7), (MG + "heartbeat_1", .4, .55, 1.), (MG + "heartbeat_3", 1.5, .55, 1.), ("ambient/underwater/enter1", 0, .5, .6)],
    "поймал папку": [("item/book/close_put1", 0, .8, .9), ("dig/cloth1", 0, 1., .5)],
    "хлопок по огню": [("dig/cloth2", 0, .9, .9), ("random/fizz", .02, 1.6, .30, .3)],
    "пепел собирается": [("dig/sand4", .12 * i, .6 + .06 * i, .3 + .07 * i) for i in range(8)] + [("enchant/soulspeed/soulspeed8", .1, .6, .8), ("block/sculk_catalyst/place2", .5, .5, .6)],
    "тени ползут": [(AM + "soulsand_valley/whisper3", 0, .8, .9, 3.), (f"block/sculk/spread2", .1, .6, .7), ("block/sculk/spread4", .7, .6, .7), ("mob/endermen/idle3", .6, .5, .5)],
    # крыша
    "бег демона": [(MG + f"step_{i % 4 + 1}", .27 * i, .85, 1., .35) for i in range(7)] + [("item/mace/smash_ground1", .27 * i, .8, .35, .3) for i in range(7)],
    "рука отрастает": [("block/honeyblock/break3", .14 * i, .6 + .05 * i, .7) for i in range(6)] + [("block/sculk/charge2", 0, .6, .8), ("mob/slime/big3", .3, .5, .6), ("block/bone_block/break2", .6, .7, .6)],
    "кулак по железу": [(HP + "strong3", 0, .9, .9), ("item/shield/block3", 0, .9, .7), ("mob/zombie/metal3", 0, 1., .4, .4), ("item/armor/equip_iron5", .03, .8, .4)],
    "плащ": [("item/armor/equip_leather5", 0, .6, .8), ("mob/phantom/flap3", 0, .7, .7), ("mob/phantom/flap1", .5, .6, .5)],
    "вспышка": [("random/explode1", 0, .5, 1., 3.), (MG + "sonic_boom2", 0, .7, .8), ("block/beacon/power1", 0, .8, .8, 3.), ("item/trident/thunder2", 0, .6, .8, 3.2), ("block/bell/resonate", 0, 1.2, .5)],
    # кладбище, архив, 668
    "печенье на камень": [("dig/gravel1", 0, 1.8, .4, .12), ("step/stone1", 0, 1.8, .4, .10)],
    "кулак по камню": [("step/stone6", 0, .6, 1., .3), (HP + "weak2", 0, .7, .8), ("dig/stone4", 0, .8, .3, .15)],
    "штамп": [("dig/wood2", 0, .6, 1., .3), ("tile/piston/out", 0, .9, .6, .2), ("item/book/close_put2", .0, .6, .7), ("item/mace/smash_ground1", 0, 1., .4, .4)],
    "дверца скрипит": [("random/door_open", 0, .45, .8), ("mob/creaking/creaking_sway2", .1, .7, .6), ("block/iron_door/open2", .2, .45, .35, 1.4, 1200)],
    "старый телефон": [("note/bell", .045 * i, 1.35 if i % 2 else 1.7, .5, .3) for i in range(28)] + [("note/iron_xylophone", .045 * i, 1.35 if i % 2 else 1.7, .12, .2) for i in range(28)],
})


def path(n):
    for d in (OLD, CACHE):
        p = os.path.join(d, *n.split("/")) + ".ogg"
        if os.path.exists(p):
            return p


def fetch(names):
    """Чего нет на диске, скачать с сервера Mojang."""
    miss = sorted({n for n in names if not path(n)})
    if not miss:
        return
    g = lambda u: urllib.request.urlopen(u, timeout=30).read()       # noqa: E731
    m = json.loads(g(META))
    v = json.loads(g(next(q["url"] for q in m["versions"] if q["id"] == m["latest"]["release"])))
    ob = json.loads(g(v["assetIndex"]["url"]))["objects"]

    def one(n):
        o = ob.get(f"minecraft/sounds/{n}.ogg")
        if not o:
            return n
        p = os.path.join(CACHE, *n.split("/")) + ".ogg"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        a = g(f"https://resources.download.minecraft.net/{o['hash'][:2]}/{o['hash']}")
        open(p, "wb").write(a)
    with ThreadPoolExecutor(8) as t:
        bad = [q for q in t.map(one, miss) if q]
    if bad:
        raise SystemExit("нет в игре: " + ", ".join(bad))


_C = {}


def dec(n, pitch, lo=None, hi=None):
    k = n, round(pitch, 3), lo, hi
    if k not in _C:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path(n), "-af", f"aresample={SR},asetrate={int(SR * pitch)},aresample={SR}" + (f",lowpass=f={lo}:p=2" if lo else "") + (f",highpass=f={hi}:p=2" if hi else ""), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True)
        a = np.frombuffer(r.stdout, "f4").reshape(-1, 2).astype(float)
        _C[k] = a / (np.abs(a).max() + 1e-9)
    return _C[k]


def make(name):
    """Собрать звук: стерео, 48 кГц, пик −1 дБ."""
    L = []
    for n, t, p, g, *cut in S[name]:
        a = dec(n, p, *cut[1:]) * g
        if cut and cut[0]:
            m = min(len(a), int(cut[0] * SR))
            f = np.ones(m)
            k = min(m, int(.35 * cut[0] * SR))
            f[-k:] = np.linspace(1, 0, k) ** 1.6
            a = a[:m] * f[:, None]
        L.append((int(t * SR), a))
    o = np.zeros((max(i + len(a) for i, a in L) + int(.05 * SR), 2))
    for i, a in L:
        o[i:i + len(a)] += a
    o = np.tanh(o * 1.15) if np.abs(o).max() > 1 else o              # мягкое ограничение: выстрел плотнее, без хрипа
    return o / (np.abs(o).max() + 1e-9) * .89


def save(p, a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", p], input=a.astype("f4").tobytes(), check=True)


OUT = sys.argv[1] if len(sys.argv) > 1 else "."
CACHE = os.environ.get("MC_SOUNDS", os.path.join(OUT, "игра"))
if __name__ == "__main__":
    L = sys.argv[2:] or list(S)
    fetch([q[0] for n in L for q in S[n]])
    for n in L:
        a = make(n)
        save(os.path.join(OUT, n + ".wav"), a)
        print(f"{n:28s} {len(a) / SR:4.1f} с  слоёв {len(S[n])}")
