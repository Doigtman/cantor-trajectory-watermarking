"""Test de bout en bout du son (registre temporaire).  python tests/test_son.py
Nécessite sons_test/ (outils/voix_tts.ps1) et soundfile. Le décodage que fait le
navigateur (MP3, Opus… -> WAV 16 kHz mono, champ « pcm ») est simulé ici avec soundfile."""
import io, os, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
os.environ["CANTOR_DATA"] = tempfile.mkdtemp()
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from fastapi.testclient import TestClient
from app.serveur import app
from experience_son import ATTAQUES, remplacer

c = TestClient(app)


def wav(x, sr):
    b = io.BytesIO(); sf.write(b, x, sr, format="WAV", subtype="PCM_16"); return b.getvalue()


def comme_navigateur(x, sr):  # ce que fait versWav16k() dans la page
    return wav(np.clip(resample_poly(x, 16000, sr) if sr != 16000 else x, -1, 1), 16000)


def encode(x, sr, fmt, sub, **kw):
    b = io.BytesIO(); sf.write(b, x, sr, format=fmt, subtype=sub, **kw); return b.getvalue()


x, sr = sf.read("sons_test/fr4.wav")
autre, s_a = sf.read("sons_test/Ring05.wav")
autre = resample_poly(autre.mean(1) if autre.ndim == 2 else autre, sr, s_a)
r = c.post("/api/labelliser", files={"fichier": ("fr4.wav", wav(x, sr))}, data={"titre": "message"})
assert r.status_code == 200, r.text
cid = r.json()["id"]; print("labellisé :", cid, r.json()["media"], r.json()["duree_s"], "s,", r.json()["taille_empreinte_octets"], "octets")
c.post("/api/labelliser", files={"fichier": ("en1.wav", open("sons_test/en1.wav", "rb").read())})

mp3 = encode(x, sr, "MP3", "MPEG_LAYER_III", bitrate_mode="CONSTANT", compression_level=0.6)
y_op, s_op = ATTAQUES["Opus ~19 kbit/s (note vocale)"](x, sr)
# Montage net (4 s de parole remplacées par de la musique). Les montages fins (même voix,
# 0,6 s, coupes, insertions) sont souvent manqués par son-0.1 : voir resultats/son.txt.
# Ce test vérifie la chaîne de l'appli, pas la sensibilité.
fals, zone = remplacer(x, sr, autre, d=4.0)
y_f, s_f = ATTAQUES["Opus ~19 kbit/s (note vocale)"](fals, sr)
rog = ATTAQUES["rognage 0,3 s début et fin"](x, sr)
cas = {
    "identique": ({"fichier": ("a.wav", wav(x, sr))}, "identique"),
    "MP3 ~64 kbit/s (via navigateur)": ({"fichier": ("a.mp3", mp3), "pcm": ("p.wav", comme_navigateur(*sf.read(io.BytesIO(mp3))))}, "authentique"),
    "note vocale Opus": ({"fichier": ("a.wav", wav(y_op, s_op))}, "authentique"),
    "téléphone 8 kHz": ({"fichier": ("a.wav", wav(*ATTAQUES["téléphone (8 kHz)"](x, sr)))}, "authentique"),
    "rognée 0,3 s début et fin": ({"fichier": ("a.wav", wav(*rog))}, "authentique"),
    f"4 s -> musique ({zone[0]:.1f}-{zone[1]:.1f} s)": ({"fichier": ("a.wav", wav(fals, sr))}, "retouche"),
    "4 s -> musique, puis Opus": ({"fichier": ("a.wav", wav(y_f, s_f))}, "retouche"),
    "son jamais labellisé": ({"fichier": ("a.wav", open("sons_test/fr2.wav", "rb").read())}, "inconnu"),
}
ok = True
for nom, (files, attendu) in cas.items():
    t = time.time()
    j = c.post("/api/verifier", files=files).json()
    good = j.get("verdict") == attendu; ok &= good
    print(f"{'OK ' if good else 'ÉCHEC'} {nom:34} -> {j.get('verdict', j):11} {j.get('scores_canaux', '')} "
          f"{j.get('zone_temps_s', '')} {j.get('rognage_s', '')} ({time.time() - t:.1f}s)")
j = c.post("/api/verifier", files={"fichier": ("a.wav", wav(x[: sr // 2], sr))}).json()
print("trop court ->", j.get("detail")); ok &= "trop court" in str(j.get("detail"))
print(c.get("/api/etat").json()["version_courante"])
sys.exit(0 if ok else 1)
