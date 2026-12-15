"""s0_050 · Тот, кого оно выберет (7 с = 168 кадров). «Rynos Theme».

Новая картинка: маленькая фигурка держит светящееся яйцо, фигурка залита
светом, лица не видно. Камера отъезжает: это роспись «избранный» на южной
стене комнаты яйца, рядом — обсидиановый постамент с яйцом; у постамента
стоят двое часовых в старой броне.
"""

from mcfilm import anim, look, sets, sfx, world

from shots import s0_common as S0

F0, F1 = 1, 168
T_BACK = 40                          # картинка оживает — камера отъезжает

CHAIN = {"helmet": "chainmail", "chest": "chainmail", "legs": "chainmail", "boots": "chainmail"}


def build():
    info = world.build(seed=7, frames=(F0, F1), castle_on=True, fog_density=0.014,
                       clouds=False, banners=False)
    Z = info["castle_z"]
    cam = look.camera("Cam", lens=40)
    view = look.view_proxy([(F0, cam)])
    room = sets.egg_room(Z, (F0, F1), camera=view, moon=False, aura_rate=4.0)
    c = sets.ROOM_C
    floor = Z + sets.ROOM_FLOOR

    # роспись залита светом: тёплый свет на середину картинки (фигурка)
    glow = look.area("MuralGlow", (0.5, 19.6, Z + 44.2), (0.5, 17.0, Z + 43.5), size=1.6,
                     power=0.0, color=(1.0, 0.86, 0.55), shadow=False)
    for f, e in ((F0, 160.0), (T_BACK, 160.0), (F1, 60.0)):
        glow.data.energy = e
        glow.data.keyframe_insert("energy", frame=f)

    # двое часовых у постамента (запад и восток), лицом на север, к лестнице
    for i, (nm, skin, dx) in enumerate((("Gd0", "steve", -1.9), ("Gd1", "ari", 2.9))):
        ch = sets.knight(nm, skin, armor={**CHAIN, "chest": "gold" if i else "chainmail"},
                         weapon="iron_sword")
        a = anim.Anim(ch)
        a.place(F0, (c[0] + dx - 0.5, c[1] + 0.6, floor), turn=180.0)
        a.pose(F0, "idle", extra={"head": (4, 0, 0)})
        a.pose(S0.F_LIVE, "idle", extra={"head": (4, 0, 0)})
        a.life(S0.F_LIVE, F1, seed=31 + i, amount=0.6)
        a.finish()

    # крупно фигурка (середина росписи — x 0,5; высота Z+43,6) → назад через
    # всю комнату: постамент с яйцом между нами и росписью
    look.camera_move(cam, [
        (F0, (0.55, 18.75, Z + 43.62), (0.55, 17.0, Z + 43.6), 40),
        (T_BACK, (0.55, 18.8, Z + 43.62), (0.55, 17.0, Z + 43.6), 40),
        (F1, (0.5, 26.6, Z + 44.3), (0.5, 17.0, Z + 43.1), 24),
    ], ease="EASE_IN_OUT")

    sc, knobs = S0.book_look(F0, F1)
    look.key_knob(knobs, "sepia", F0, 0.7)
    sfx.at(F0, "item/book/open_flip3", vol=0.5)
    _ = room
    return dict(frames=(F0, F1))
