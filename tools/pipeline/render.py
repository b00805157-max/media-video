"""Render one episode from script.json + shotlist.json.

Usage: python3 render.py <episode_dir> [--voice zh_female_vv_uranus_bigtts | zh-CN-XiaoxiaoNeural]
Voices ending in _bigtts use Volcengine Doubao TTS 2.0; others use edge-tts.
Outputs into <episode_dir>/build and <episode_dir>/final.
Test-phase pipeline: card visuals, free TTS (to be replaced by the host's cloned voice),
synthesized beat (to be replaced by the Suno library).
"""
import argparse, asyncio, json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BG, GOLD, TEXT, DIM = (11, 11, 12), (201, 162, 39), (245, 241, 232), (120, 112, 96)
ZH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
EN = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
EN_REG = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
GAP = 0.28  # seconds of silence after each line
CA = "/root/.ccr/ca-bundle.crt"


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True).stdout
    return float(out.strip())


# ---------- voice ----------
async def _tts(text, out, voice, rate):
    import certifi
    if os.path.exists(CA):
        certifi.where = lambda: CA
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate=rate)
    with open(out, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])


def tts_doubao(text, out, speaker, speed=10):
    """Volcengine Doubao TTS 2.0. The API key is injected by the session proxy."""
    import base64, urllib.request
    body = json.dumps({"user": {"uid": "pipeline"}, "req_params": {
        "text": text, "speaker": speaker,
        "audio_params": {"format": "mp3", "sample_rate": 24000, "speech_rate": speed}}}).encode()
    req = urllib.request.Request("https://openspeech.bytedance.com/api/v3/tts/unidirectional", body, {
        "Content-Type": "application/json", "X-Api-Resource-Id": "seed-tts-2.0",
        "X-Api-Key": "proxy-injected"})
    buf = b""
    with urllib.request.urlopen(req, timeout=60) as r:
        for line in r.read().decode().splitlines():
            if line.strip():
                j = json.loads(line)
                if j.get("data"):
                    buf += base64.b64decode(j["data"])
                elif j.get("code") not in (0, 20000000):
                    raise RuntimeError(f"doubao tts: {j}")
    open(out, "wb").write(buf)


def tts(text, out, voice, rate="+6%"):
    if voice.endswith("_bigtts"):
        return tts_doubao(text, out, voice)
    asyncio.run(_tts(text, out, voice, rate))


# ---------- cards ----------
def font(path, size):
    return ImageFont.truetype(path, size)


def draw_screw(d, cx, cy, r, color, width=10):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=width)
    a = math.radians(35)
    dx, dy = math.cos(a) * r * 0.62, math.sin(a) * r * 0.62
    d.line([cx - dx, cy - dy, cx + dx, cy + dy], fill=color, width=width)


def draw_screwdriver(d, cx, cy, color):
    d.rounded_rectangle([cx - 34, cy - 170, cx + 34, cy - 20], radius=22, outline=color, width=10)
    d.line([cx, cy - 20, cx, cy + 150], fill=color, width=12)
    d.line([cx - 16, cy + 150, cx + 16, cy + 150], fill=color, width=12)


def card(spec, path, progress):
    img = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.1, H * 0.18, W * 0.9, H * 0.62], fill=(48, 38, 12))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 0.9)
    d = ImageDraw.Draw(img)
    accent = spec.get("accent")
    # kicker
    kick = spec.get("kicker", "")
    has_cjk = any("一" <= c <= "鿿" for c in kick)
    kf = font(ZH if has_cjk else EN, 40 if has_cjk else 34)
    d.text((W / 2, 300), kick, font=kf, fill=GOLD, anchor="mm")
    d.line([W / 2 - 60, 345, W / 2 + 60, 345], fill=GOLD, width=3)
    # icon
    icon, iy = spec.get("icon"), 560
    if icon == "screw":
        draw_screw(d, W / 2, iy, 110, GOLD, 12)
    elif icon == "screwdriver":
        draw_screwdriver(d, W / 2, iy, GOLD)
    elif icon == "bracelet":
        rx, ry, cy = 300, 150, iy + 20
        d.ellipse([W / 2 - rx, cy - ry, W / 2 + rx, cy + ry], outline=GOLD, width=26)
        d.ellipse([W / 2 - rx + 44, cy - ry + 38, W / 2 + rx - 44, cy + ry - 38], outline=(90, 72, 20), width=6)
        for ang in (200, 245, 295, 340, 20):
            a_ = math.radians(ang)
            draw_screw(d, W / 2 + rx * math.cos(a_) * 0.93, cy + ry * math.sin(a_) * 0.93, 22, BG, 6)
            draw_screw(d, W / 2 + rx * math.cos(a_) * 0.93, cy + ry * math.sin(a_) * 0.93, 18, (255, 226, 140), 4)
    elif icon == "screw_row":
        for i, x in enumerate((W / 2 - 230, W / 2, W / 2 + 230)):
            draw_screw(d, x, iy, 70, GOLD if i == 1 else DIM, 9)
    # big text
    big = spec.get("big", "")
    flat = big.replace("\n", "")
    is_num = not any("\u4e00" <= ch <= "\u9fff" for ch in flat)
    longest = max(len(s) for s in big.split("\n"))
    if is_num:
        size = 230 if longest <= 5 else (150 if longest <= 9 else 112)
    else:
        size = 120 if longest <= 6 else (100 if longest <= 8 else 86)
    bf = font(EN if is_num else ZH, size)
    top = 820 if icon else 640
    d.multiline_text((W / 2, top), big, font=bf, fill=GOLD if accent or is_num else TEXT,
                     anchor="ma", align="center", spacing=int(size * 0.25))
    if spec.get("small"):
        d.text((W / 2, top + (size * 1.3) * (big.count("\n") + 1) + 40), spec["small"],
               font=font(ZH, 44), fill=DIM, anchor="mm")
    # progress bar + brand tag
    d.rectangle([0, H - 14, int(W * progress), H], fill=GOLD)
    d.text((60, 120), "好东西的生意", font=font(ZH, 34), fill=DIM, anchor="lm")
    img.save(path)


# ---------- music ----------
def synth_beat(path, total, drop_at, bpm=100, sr=44100):
    n = int(total * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    beat = 60 / bpm

    def env(length, decay):
        x = np.arange(int(length * sr)) / sr
        return np.exp(-x * decay)

    def place(sig, at):
        i = int(at * sr)
        if i >= n:
            return
        j = min(n, i + len(sig))
        out[i:j] += sig[: j - i]

    k_len = 0.35
    kx = np.arange(int(k_len * sr)) / sr
    kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-kx * 30)) * kx) * env(k_len, 9)
    hat = np.random.default_rng(1).normal(0, 1, int(0.05 * sr)) * env(0.05, 80) * 0.25
    bass_notes = [55.0, 55.0, 65.41, 49.0]
    b = 0
    tt = 0.0
    while tt < total:
        full = tt >= drop_at
        if full or int(tt / beat) % 2 == 0:
            place(kick * (1.0 if full else 0.6), tt)
        place(hat, tt + beat / 2)
        if full:
            place(hat * 0.7, tt)
            f = bass_notes[(b // 4) % 4]
            bl = beat * 0.9
            bx = np.arange(int(bl * sr)) / sr
            place(np.sin(2 * np.pi * f * bx) * env(bl, 3) * 0.5, tt)
        b += 1
        tt += beat
    # half-second silence before the drop
    s, e = int((drop_at - 0.5) * sr), int(drop_at * sr)
    out[max(0, s):e] *= 0.05
    out[-int(1.5 * sr):] *= np.linspace(1, 0, int(1.5 * sr))
    out = out / (np.abs(out).max() + 1e-9) * 0.8
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


# ---------- subtitles ----------
def ass_time(s):
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


PUNCT = "，。：；？！、）》」"


def wrap_cjk(text, maxc=13):
    """Subtitle rows. Explicit breaks: '|' in the script text. Fallback: break after
    punctuation, never start a row with punctuation, keep 'A·B' names and Latin words whole."""
    if "|" in text:
        return r"\N".join(p.strip() for p in text.split("|"))
    import re
    tokens = re.findall(r"[一-鿿]+·[一-鿿]+|[A-Za-z0-9]+|.", text)
    rows, cur = [], ""
    for tok in tokens:
        if tok in PUNCT:
            cur += tok
            if len(cur) >= maxc * 0.5:
                rows.append(cur); cur = ""
            continue
        if len(cur) + len(tok) > maxc and cur:
            rows.append(cur); cur = ""
        cur += tok
    if cur:
        if rows and len(cur) <= 2:
            rows[-1] += cur
        else:
            rows.append(cur)
    return r"\N".join(r.strip() for r in rows)


def write_subs(lines, ass_path, srt_path, disclaimer, total):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,WenQuanYi Zen Hei,48,&H00E8F1F5,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,3,1,2,90,90,330,1
Style: Note,WenQuanYi Zen Hei,30,&H00607078,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, srt = [], []
    for i, ln in enumerate(lines, 1):
        ev.append(f"Dialogue: 0,{ass_time(ln['start'])},{ass_time(ln['end'])},Sub,,0,0,0,,{wrap_cjk(ln['text'])}")
        a, b = ln["start"], ln["end"]
        fmt = lambda x: f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round((x%1)*1000)):03d}"
        srt.append(f"{i}\n{fmt(a)} --> {fmt(b)}\n{ln['text'].replace('|', '')}\n")
    ev.append(f"Dialogue: 0,{ass_time(0)},{ass_time(total)},Note,,0,0,0,,{disclaimer}  AI配音·测试片")
    open(ass_path, "w").write(head + "\n".join(ev) + "\n")
    open(srt_path, "w").write("\n".join(srt))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep")
    ap.add_argument("--voice", default="zh_female_vv_uranus_bigtts")
    a = ap.parse_args()
    ep = os.path.abspath(a.ep)
    build, final = os.path.join(ep, "build"), os.path.join(ep, "final")
    os.makedirs(build, exist_ok=True); os.makedirs(final, exist_ok=True)
    script = json.load(open(os.path.join(ep, "script.json")))
    shots = {s["line_id"]: s for s in json.load(open(os.path.join(ep, "shotlist.json")))}
    lines = script["lines"]

    # 1. voice per line
    t = 0.0
    for ln in lines:
        mp3 = os.path.join(build, f"{ln['id']}.mp3")
        if not os.path.exists(mp3) or os.path.getsize(mp3) == 0:
            tts(ln["text"].replace("|", ""), mp3, a.voice)
        d = probe_dur(mp3)
        ln["start"], ln["end"] = t, t + d
        ln["dur"] = d + GAP
        t += d + GAP
    total = t + 0.6
    lines[-1]["dur"] += 0.6

    # voice track
    lst = os.path.join(build, "voice_list.txt")
    with open(lst, "w") as f:
        for ln in lines:
            f.write(f"file '{os.path.join(build, ln['id'])}.mp3'\n")
    parts = []
    for ln in lines:
        wav = os.path.join(build, f"{ln['id']}_pad.wav")
        run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(build, f"{ln['id']}.mp3"),
             "-af", f"apad=whole_dur={ln['dur']:.3f}", "-ar", "44100", "-ac", "1", wav])
        parts.append(wav)
    voice = os.path.join(build, "voice.wav")
    run(["ffmpeg", "-v", "error", "-y", *sum([["-i", p] for p in parts], []), "-filter_complex",
         "".join(f"[{i}:a]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[a]",
         "-map", "[a]", voice])

    # 2. visuals: one card clip per line, slow push-in
    clips = []
    for ln in lines:
        png = os.path.join(build, f"{ln['id']}.png")
        card(shots[ln["id"]], png, progress=ln["end"] / total)
        frames = max(1, round(ln["dur"] * FPS))
        mp4 = os.path.join(build, f"{ln['id']}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-vf",
             f"scale=1188:2112,zoompan=z='min(zoom+0.0007,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}",
             "-frames:v", str(frames), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", mp4])
        clips.append(mp4)
    vlist = os.path.join(build, "clips.txt")
    open(vlist, "w").write("".join(f"file '{c}'\n" for c in clips))
    video_raw = os.path.join(build, "video_raw.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", vlist, "-c", "copy", video_raw])

    # 3. music with drop aligned to the 'drop' line
    drop = next((ln["start"] for ln in lines if ln["segment"] == "drop"), total / 2)
    music = os.path.join(build, "music.wav")
    synth_beat(music, total, drop)

    # 4. mix: duck music under voice, normalise to -14 LUFS
    mix = os.path.join(build, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", music, "-filter_complex",
         "[0:a]asplit=2[v1][v2];[1:a]volume=0.32[m];[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
         "[v1][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
         "-map", "[out]", "-ar", "44100", mix])

    # 5. subtitles + final
    ass, srt = os.path.join(build, "subs.ass"), os.path.join(final, "字幕.srt")
    write_subs(lines, ass, srt, script.get("disclaimer", ""), total)
    out = os.path.join(final, "成片.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", video_raw, "-i", mix, "-vf", f"ass={ass}",
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])

    # 6. cover
    cover_spec = dict(shots[lines[0]["id"]]); cover_spec["kicker"] = "卡地亚 LOVE"
    card(cover_spec, os.path.join(final, "封面.jpg"), progress=0)

    json.dump([{k: ln[k] for k in ("id", "text", "start", "end")} for ln in lines],
              open(os.path.join(build, "timing.json"), "w"), ensure_ascii=False, indent=1)
    print(f"done {out} {total:.1f}s")


if __name__ == "__main__":
    main()
