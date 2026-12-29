"""Latvian narration: python voice.py script.json out.wav  -> also writes script.json's timing to out.json (one entry per caption chunk).
Voice: Piper 'aivars' (CC0). script.json: {"speed":1.05,"gap":0.18,"lines":["Teikums.", ...]}; put | between caption chunks, *word* for the highlighted word."""
import json, os, re, sys, urllib.request, tarfile, numpy as np, soundfile as sf
D = os.path.expanduser("~/.cache/kaapa-voice"); M = D + "/vits-piper-lv_LV-aivars-medium"
if not os.path.exists(M):
    os.makedirs(D, exist_ok=True); f, _ = urllib.request.urlretrieve("https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-lv_LV-aivars-medium.tar.bz2"); tarfile.open(f).extractall(D, filter="data")
from piper import PiperVoice, SynthesisConfig
S = json.load(open(sys.argv[1])); V = PiperVoice.load(M + "/lv_LV-aivars-medium.onnx"); C = SynthesisConfig(length_scale=1 / S.get("speed", 1.0), noise_scale=.6, noise_w_scale=.7)
out, caps, at, sr, lines = [], [], S.get("lead", .15), 22050, []
out.append(np.zeros(int(at * sr)))
for ln in S["lines"]:
    chunks = [c.strip() for c in ln.split("|")]; x = np.concatenate([c.audio_float_array for c in V.synthesize(re.sub(r"[|*]", "", S.get("say", {}).get(ln, ln)).replace("  ", " "), C)])
    on = np.where(np.abs(x) > .015)[0]; x = x[max(0, on[0] - 400):on[-1] + 900]; L = len(x) / sr
    w = [len(re.sub(r"[^\w]", "", c)) + 1.5 + (3 if c[-1] in ",:" else 0) for c in chunks]; k = at
    lines.append(round(at, 3))
    for c, q in zip(chunks, w): d = L * q / sum(w); caps.append([round(k, 3), round(k + d, 3), c]); k += d
    out += [x, np.zeros(int(S.get("gap", .18) * sr))]; at += L + S.get("gap", .18)
y = np.concatenate(out); y = y / np.abs(y).max() * .92; sf.write(sys.argv[2], y, sr); json.dump({"dur": round(at, 2), "lines": lines, "caps": caps}, open(sys.argv[2].replace(".wav", ".json"), "w"), ensure_ascii=False); print(round(at, 2), lines)
