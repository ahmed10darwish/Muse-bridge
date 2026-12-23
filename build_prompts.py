#!/usr/bin/env python3
"""Muse-bridge: يبني برومبتات الصور (Muse) والحركة (Instinct) من ملف الحلقة.

الاستخدام:
    python3 build_prompts.py
يطلع:
    out/muse_shots.txt        -> برومبت صورة لكل لقطة (تتحط في Muse)
    out/instinct_shots.txt    -> برومبت حركة لكل لقطة (تتحط في Instinct)
    out/shotlist_ar.txt       -> ورقة اللقطات بالتوقيتات (للمراجعة)
    out/ffmpeg_concat.txt     -> أمر تجميع اللقطات في فيلم واحد
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def load(path):
    with open(os.path.join(HERE, path), encoding="utf-8") as f:
        return json.load(f)


def main():
    bible = load("series_bible.json")
    ep = load("episode_001_amir_layla.json")
    os.makedirs(OUT, exist_ok=True)

    loc = bible["location"]["lock_en"]
    style = bible["style"]
    seed = bible["format"]["seed"]
    chars = bible["characters"]

    muse_lines = [
        "=== MUSE · سلسلة أمير وليلى · الحلقة 1 ===",
        "الصق «الكلام الثابت» ده مرة واحدة في أول البرومبت وبعدين لكل لقطة الصق سطرها:",
        "",
        f"STYLE LOCK: {style}",
        f"LOCATION LOCK: {loc}",
        f"FORMAT: {bible['format']['aspect']}, {bible['format']['resolution']}, seed {seed}",
        "",
        "CHARACTER LOCK (copy verbatim):",
        f"- {chars['amir']['lock_en']}",
        f"- {chars['layla']['lock_en']}",
        "",
        "HARD RULES: no text, no logos, no extra people, no nudity. Same face, hair, wardrobe every shot.",
        "",
        "=" * 70,
        "",
    ]

    instinct_lines = [
        "=== INSTINCT · تحريك اللقطات · الحلقة 1 ===",
        "لكل لقطة: ارفع صورة اللقطة من Muse ثم الصق سطر الحركة بتاعها.",
        "",
        "GLOBAL MOTION LOCK:",
        "Only animate what the script says. Micro-motion only: breathing, blink, head turn, hand gesture, lip movement.",
        "24fps, subtle handheld micro-shake, light film grain, natural room tone. No zoom, no new characters, no morphing faces.",
        "If there is a dialogue line: lips move in sync with that line only. Keep the face identical to the input keyframe.",
        "",
        "=" * 70,
        "",
    ]

    sheet = ["الحلقة 1 · أمير وليلى · 3 دقايق · 12 مشهد × 3 لقطات × 5 ثواني", ""]
    concat = []

    for sc in ep["scenes"]:
        sheet.append(f"[{sc['t0']} – {sc['t1']}] مشهد {sc['scene']}: {sc['title_ar']}")
        muse_lines.append(f"--- SCENE {sc['scene']} · {sc['t0']}–{sc['t1']} ---")
        instinct_lines.append(f"--- SCENE {sc['scene']} · {sc['t0']}–{sc['t1']} ---")
        for sh in sc["shots"]:
            who_en = " and ".join(chars[w]["lock_en"] for w in sh["who"])
            muse = (
                f"[{sh['id']}] | {who_en} | {loc} | {sh['lens']} | {sh['framing']} | "
                f"emotion: {sh.get('emotion_en', sh['emotion'])} | action at start of shot: {sh.get('action_en', sh['action'])} | "
                f"seed {seed} | {style}"
            )
            inst = (
                f"[{sh['id']}] 5s | keyframe: {sh['id']}.png | motion: {sh.get('action_en', sh['action'])} | "
                f"{'dialogue (ar-EG): «' + sh['line'] + '» — lip-sync on this line only' if sh['line'] else 'no dialogue, breath and room tone only'} | "
                f"24fps, micro-shake, grain, {sh['lens']}, camera almost static"
            )
            muse_lines += [f"{muse}", ""]
            instinct_lines += [f"{inst}", ""]
            sheet.append(f"   {sh['id']} | 5s | {sh['framing']} | {sh['emotion']} | {sh['action']}" + (f" | «{sh['line']}»" if sh["line"] else ""))
            concat.append((sh["id"], sh["line"]))
        sheet.append("")

    with open(os.path.join(OUT, "muse_shots.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(muse_lines))
    with open(os.path.join(OUT, "instinct_shots.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(instinct_lines))
    with open(os.path.join(OUT, "shotlist_ar.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(sheet))

    # قائمة concat لـ ffmpeg: كل اللقطات لازم تكون بنفس الاسم e01_s01.mp4 ... إلخ
    with open(os.path.join(OUT, "ffmpeg_concat.txt"), "w", encoding="utf-8") as f:
        for sid, _ in concat:
            f.write(f"file 'clips/{sid}.mp4'\n")

    print("OK ->", OUT)


if __name__ == "__main__":
    main()
