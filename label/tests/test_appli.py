"""Test de bout en bout de l'appli (registre temporaire).  python tests/test_appli.py"""
import io, os, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["CANTOR_DATA"] = tempfile.mkdtemp()
from PIL import Image
from skimage import data
from fastapi.testclient import TestClient
from app.serveur import app
from experiences import tamper

c = TestClient(app)


def png(im):
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


def jpg(im, q):
    b = io.BytesIO(); im.save(b, "JPEG", quality=q); return b.getvalue()


astro = Image.fromarray(data.astronaut())
coffee = Image.fromarray(data.coffee())
for n, im in (("astronaut", astro), ("coffee", coffee)):
    r = c.post("/api/labelliser", files={"fichier": (f"{n}.png", png(im))}, data={"titre": n})
    assert r.status_code == 200, r.text
    print("labellisée :", r.json()["id"], r.json()["taille_empreinte_octets"], "octets")

w, h = astro.size
forged, _ = tamper(astro, coffee)
cas = {
    "identique": png(astro),
    "JPEG 50": jpg(astro, 50),
    "réduite 50 % + JPEG 70": jpg(astro.resize((w // 2, h // 2)), 70),
    "recadrée 2 % + JPEG 80": jpg(astro.crop((10, 10, w - 10, h - 10)), 80),
    "retouchée + JPEG 80": jpg(forged, 80),
    "image jamais labellisée": png(Image.fromarray(data.chelsea())),
}
attendu = {"identique": "identique", "JPEG 50": "authentique", "réduite 50 % + JPEG 70": "authentique",
           "recadrée 2 % + JPEG 80": "authentique", "retouchée + JPEG 80": "retouche",
           "image jamais labellisée": "inconnu"}
ok = True
for nom, raw in cas.items():
    t = time.time()
    j = c.post("/api/verifier", files={"fichier": ("x.jpg", raw)}).json()
    good = j["verdict"] == attendu[nom]; ok &= good
    print(f"{'OK ' if good else 'ÉCHEC'} {nom:26} -> {j['verdict']:11} "
          f"{j.get('scores_canaux', '')} prof={j.get('profondeur_authenticite', '-')} ({time.time()-t:.1f}s)")
print(c.get("/api/etat").json())
sys.exit(0 if ok else 1)
