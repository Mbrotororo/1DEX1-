"""Весь фильм из готовых частей (внутри Blender, без ffmpeg):

    blender -b --factory-startup -P tools/join_parts.py -- final60

Берёт renders/part1_final60.mp4 … part7_final60.mp4 (какие есть, по порядку
номеров), ставит встык со звуком и пишет renders/film_final60.mp4 (H.264 +
AAC, как tools/assemble.py). Части с другим размером/частотой не смешиваются:
размер и частота — по первой части.
"""

import os
import re
import sys

import bpy

FILM = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENDERS = os.path.join(FILM, "renders")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    qdir = argv[0] if argv else "final60"
    parts = []
    for name in os.listdir(RENDERS):
        m = re.fullmatch(rf"part(\d+)_{re.escape(qdir)}\.mp4", name)
        if m:
            parts.append((int(m.group(1)), os.path.join(RENDERS, name)))
    parts.sort()
    if not parts:
        print(f"ERROR: нет renders/partN_{qdir}.mp4")
        sys.exit(1)
    print("Части: " + ", ".join(f"part{n}" for n, _ in parts))

    sc = bpy.context.scene
    sed = sc.sequence_editor_create()
    at = 1
    for n, path in parts:
        mv = sed.strips.new_movie(f"part{n}", path, channel=2, frame_start=at)
        sd = sed.strips.new_sound(f"part{n}_snd", path, channel=1, frame_start=at)
        if at == 1:
            fps = mv.fps if getattr(mv, "fps", 0) else 60.0
            el = mv.elements[0] if len(mv.elements) else None
            w = el.orig_width if el is not None and el.orig_width else 1920
            h = el.orig_height if el is not None and el.orig_height else 1080
        dur = mv.frame_final_duration
        sd.frame_final_end = mv.frame_final_end
        print(f"part{n}: кадры {at}–{at + dur - 1} ({dur / fps:.1f} с)")
        at += dur

    sc.render.resolution_x, sc.render.resolution_y = int(w), int(h)
    sc.render.resolution_percentage = 100
    sc.render.fps, sc.render.fps_base = int(round(fps)), 1.0
    sc.frame_start, sc.frame_end = 1, at - 1
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.use_sequencer = True
    sc.render.use_compositing = False
    im = sc.render.image_settings
    if hasattr(im, "media_type"):
        im.media_type = "VIDEO"
    im.file_format = "FFMPEG"
    ff = sc.render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    ff.constant_rate_factor = "HIGH"
    ff.ffmpeg_preset = "GOOD"
    ff.gopsize = int(round(fps))
    ff.audio_codec = "AAC"
    ff.audio_bitrate = 256
    ff.audio_channels = "STEREO"
    ff.audio_mixrate = 48000
    out = os.path.join(RENDERS, f"film_{qdir}.mp4")
    sc.render.filepath = out
    bpy.ops.render.render(animation=True)
    print(f"DONE {out}: {(at - 1) / fps / 60:.1f} мин, {at - 1} кадров")


main()
