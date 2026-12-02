# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Moteur de l'appli : labelliser et vérifier.

Principes pour que l'appli puisse évoluer sans casser les labels déjà délivrés :
- chaque certificat porte la VERSION du schéma qui l'a produit ;
- les partitions secrètes ne sont jamais stockées : elles sont re-dérivées de la
  clé maîtresse et de la version (HMAC) ; une nouvelle version = nouvelles mesures,
  les anciennes restent vérifiables ;
- le registre ne garde ni l'image ni de quoi la reconstruire : une empreinte de
  quelques Ko, le SHA-256 du fichier, une date, une signature Ed25519.
"""
from __future__ import annotations
import base64, hashlib, hmac, io, json, os, sqlite3, time, uuid
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
from scipy.ndimage import uniform_filter
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from cantor_label import CantorAddressing, Canal, Schema, fingerprint, carte_pixels
from cantor_label.empreinte import pack, unpack, normalize, N_CANON
from cantor_label.verif import aligner, scores_par_canal, taux_par_niveau, profondeur_authenticite
from cantor_label import son, continuite

DATA = Path(os.environ.get("CANTOR_DATA", Path(__file__).resolve().parent.parent / "donnees"))
DATA.mkdir(parents=True, exist_ok=True)


# ---------- clés ----------
def _secret(name, make):
    # En ligne, une clé peut venir d'une variable d'environnement (base64) plutôt que du disque :
    # CANTOR_CLE_MAITRESSE_BIN, CANTOR_SIGNATURE_ED25519_PEM.
    env = os.environ.get("CANTOR_" + name.upper().replace(".", "_"))
    if env:
        return base64.b64decode(env)
    p = DATA / name
    if not p.exists():
        p.write_bytes(make())
    return p.read_bytes()

MASTER = _secret("cle_maitresse.bin", lambda: os.urandom(32))
_SK = serialization.load_pem_private_key(_secret("signature_ed25519.pem", lambda: Ed25519PrivateKey.generate().private_bytes(
    serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())), None)
PUBLIC_PEM = _SK.public_key().public_bytes(serialization.Encoding.PEM,
                                           serialization.PublicFormat.SubjectPublicKeyInfo).decode()


# ---------- schémas versionnés ----------
def _rng(*label):
    d = hmac.new(MASTER, "/".join(label).encode(), hashlib.sha256).digest()
    return np.random.default_rng(int.from_bytes(d[:8], "big"))


def _secret_U(rng, gap=0.005):
    while True:
        cuts = np.sort(rng.uniform(0.15, 0.85, 2))
        if np.diff(cuts)[0] > 0.15:
            break
    w = gap * rng.uniform(0.7, 1.3, 2)
    return [(float(c - x / 2), float(c + x / 2)) for c, x in zip(cuts, w)]


def _schema_v02(version):
    canaux = []
    for nom in ("moyenne", "texture", "orientation"):
        addr = CantorAddressing(_secret_U(_rng(version, nom, "y")), 4,
                                Ux=_secret_U(_rng(version, nom, "x")), name=nom)
        canaux.append(Canal(nom, nom, addr))
    return Schema(canaux)


# Chaque version : constructeur + seuils par canal (calibrés dans experience_fines.py,
# arrondis vers le haut ; À RECALIBRER sur un jeu séparé et plus grand).
VERSIONS = {
    "img-0.2": {"media": "image", "schema": _schema_v02("img-0.2"),
                "seuils": {"moyenne": 0.20, "texture": 0.26, "orientation": 0.21},
                "inconnu": (0.80, 0.62),
                "decrit": "image ; 3 canaux (moyenne, texture, orientation), chacun lu à travers "
                          "son produit de Cantor secret ; base 3, profondeur 4 ; recalage grossier→fin"},
    # Le son vu comme une image : spectrogramme log-mel (16 kHz, 96 bandes), même chaîne.
    # Partitions secrètes propres à cette version (dérivées de « son-0.1 »).
    # Seuils : experience_son.py (validation croisée), arrondis vers le haut. À RECALIBRER.
    "son-0.1": {"media": "son", "schema": _schema_v02("son-0.1"),
                # décision sur « total » : écart binomial maximal d'une fenêtre de temps (≈ 1 s),
                # les trois canaux mis en commun. Seuil = pire copie authentique de
                # experience_son.py, avec marge : on préfère manquer un montage qu'accuser à tort.
                "seuils": {"total": 30.0},
                # jamais labellisé : accord grossier ≤ 0,84 ; copies authentiques ≥ 0,85. Marge nulle.
                "inconnu": (0.845, 0.55),
                "decrit": "son ; spectrogramme log-mel vu comme une image (aigus en haut, temps de gauche "
                          "à droite), mêmes 3 canaux et produits de Cantor secrets que l'image"},
}
VERSION_COURANTE = {"image": "img-0.2", "son": "son-0.1"}


# ---------- stockage ----------
def _db():
    c = sqlite3.connect(DATA / "registre.sqlite")
    c.execute("""CREATE TABLE IF NOT EXISTS certificats (
        id TEXT PRIMARY KEY, version TEXT, horodatage TEXT, titre TEXT,
        sha256 TEXT, empreinte BLOB, signature TEXT)""")
    c.execute("CREATE INDEX IF NOT EXISTS i_sha ON certificats(sha256)")
    return c


def _canon(rec):
    r = {k: rec[k] for k in ("id", "version", "horodatage", "titre", "sha256", "empreinte_sha256")}
    return json.dumps(r, sort_keys=True, ensure_ascii=False).encode()


def _image(raw: bytes):
    im = Image.open(io.BytesIO(raw))
    im.load()
    # Photos de téléphone : appliquer l'orientation EXIF, sinon une copie partagée
    # (pixels déjà tournés, EXIF supprimé) ne correspondrait plus à l'original.
    im = ImageOps.exif_transpose(im)
    return im.convert("RGB")


def _lire_media(raw: bytes, pcm: bytes | None = None):
    """-> (média, objet à empreinter, durée). Le son arrive soit en WAV, soit déjà
    converti par le navigateur (pcm : WAV 16 kHz mono) pour les autres formats."""
    if pcm or son.est_wav(raw):
        img, duree = son.image_du_son(pcm or raw)
        return "son", img, duree
    try:
        return "image", _image(raw), None
    except Exception:
        raise ValueError("format non reconnu (images : JPEG, PNG… ; sons : WAV, ou tout format lu par le navigateur)")


# ---------- labelliser ----------
def labelliser(raw: bytes, titre: str = "", pcm: bytes | None = None):
    media, im, duree = _lire_media(raw, pcm)
    version = VERSION_COURANTE[media]
    blob = pack(fingerprint(im, VERSIONS[version]["schema"]))
    rec = {"id": uuid.uuid4().hex[:12], "version": version,
           "horodatage": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "titre": titre[:200], "sha256": hashlib.sha256(raw).hexdigest(),
           "empreinte_sha256": hashlib.sha256(blob).hexdigest()}
    rec["signature"] = base64.b64encode(_SK.sign(_canon(rec))).decode()
    with _db() as c:
        c.execute("INSERT INTO certificats VALUES (?,?,?,?,?,?,?)",
                  (rec["id"], version, rec["horodatage"], rec["titre"], rec["sha256"], blob, rec["signature"]))
    rec["taille_empreinte_octets"] = len(blob)
    rec["media"] = media
    if duree is not None:
        rec["duree_s"] = round(duree, 2)
    return rec


def certificat(cid):
    with _db() as c:
        row = c.execute("SELECT id,version,horodatage,titre,sha256,empreinte,signature FROM certificats WHERE id=?",
                        (cid,)).fetchone()
    if not row:
        return None
    rec = dict(zip(("id", "version", "horodatage", "titre", "sha256", "empreinte", "signature"), row))
    rec["empreinte_sha256"] = hashlib.sha256(rec["empreinte"]).hexdigest()
    return rec


def _public(rec):
    return {k: rec[k] for k in ("id", "version", "horodatage", "titre", "sha256", "empreinte_sha256", "signature")}


# ---------- vérifier ----------
def _rechercher(im, media="image", k=1):
    """Sans identifiant : on compare les niveaux 1-2 du canal d'index à tout le registre
    du même média. Renvoie les identifiants des k certificats les plus proches."""
    notes = []
    q_par_version = {}
    with _db() as c:
        rows = c.execute("SELECT id, version, empreinte FROM certificats").fetchall()
    for cid, version, blob in rows:
        if version not in VERSIONS or VERSIONS[version]["media"] != media:
            continue
        sch = VERSIONS[version]["schema"]
        if version not in q_par_version:
            q_par_version[version] = fingerprint(im, sch)
        q, ref = q_par_version[version], unpack(blob, sch)
        keys = [("moyenne", 1), ("moyenne", 2)]
        s = np.mean([np.mean(q[k][0][ref[k][2]] == ref[k][0][ref[k][2]]) for k in keys])
        notes.append((float(s), cid))
    notes.sort(key=lambda t: -t[0])
    return [cid for _, cid in notes[:k]]


# Une coupe ou une insertion décale tout ce qui suit : le bon certificat n'est plus toujours
# le plus proche aux niveaux grossiers. Pour un son non reconnu, on essaie les premiers candidats.
CANDIDATS_SON = 3


def _montage_son(im, duree, cids):
    """Cherche une coupe ou une insertion par rapport aux certificats `cids`.
    -> (certificat, résultat de continuite.analyser) ou None."""
    trouves = []
    for cid in cids:
        rec = certificat(cid)
        if rec is None or VERSIONS.get(rec["version"], {}).get("media") != "son":
            continue
        sch = VERSIONS[rec["version"]]["schema"]
        r = continuite.analyser(im, unpack(rec["empreinte"], sch), sch, duree)
        if continuite.montage(r):
            trouves.append((rec, r))
    return max(trouves, key=lambda t: t[1]["accord2"]) if trouves else None


def _reponse_montage(im, duree, rec, r):
    """Verdict pour une coupe ou une insertion. Le recalage global n'a pas de sens ici (il ne
    peut pas suivre le saut) : on montre la copie elle-même, avec une bande à l'endroit du montage."""
    t0, t1, d = r["instant_s"], r["fin_s"], r["saut_s"]
    col = lambda t: t / duree * N_CANON
    bande = np.zeros(N_CANON)
    a, b = int(col(t0)), int(np.ceil(col(t1)))
    bande[max(0, a - 3):min(N_CANON, b + 3)] = 1.0
    if r["type"] == "coupe":
        quoi = f"Il manque probablement un passage d'environ {d:.1f} s, coupé vers {t0:.1f} s"
    else:
        quoi = f"Un passage d'environ {d:.1f} s a probablement été ajouté, vers {t0:.1f} s – {t1:.1f} s"
    return {"verdict": "retouche", "media": "son",
            "message": f"Montage détecté. {quoi} (en orange ; le temps, dans la copie, va de gauche à "
                       "droite, les aigus sont en haut). Le reste n'a pas été contrôlé en détail.",
            "certificat": _public(rec), "signature_valide": _sig_ok(rec),
            "duree_s": round(duree, 2), "zone_temps_s": [round(t0, 1), round(t1, 1)],
            "montage": {"type": r["type"], "duree_s": round(d, 2)},
            "continuite": {"score": round(r["score"], 2), "accord": round(r["accord2"], 3)},
            "alertes": {"continuite": round(r["score"], 2)},
            "carte": _carte_png(normalize(im), None, bande)}


def _carte_png(x, carte, profil=None):
    """Image recalée en gris + zones de désaccord en orange : fenêtres de 64 px pour
    une image ; pour un son, bandes verticales (intervalles de temps) tirées du profil."""
    if profil is not None:
        p = np.clip((profil - np.percentile(profil, son.Q_FOND)) / 0.25, 0, 1)
        heat = np.tile(p[None, :], (x.shape[0], 1))
    else:
        heat = uniform_filter(carte, 64, mode="nearest")
        heat = np.clip((heat - np.median(heat)) / 0.25, 0, 1)
    g = np.clip(x, 0, 255) * 0.75 + 40
    rgb = np.stack([g, g, g], -1)
    orange = np.array([235, 104, 52], float)
    rgb = rgb * (1 - heat[..., None] * 0.8) + orange * heat[..., None] * 0.8
    b = io.BytesIO()
    Image.fromarray(rgb.astype(np.uint8)).save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def verifier(raw: bytes, cid: str | None = None, pcm: bytes | None = None):
    sha = hashlib.sha256(raw).hexdigest()
    with _db() as c:
        row = c.execute("SELECT id FROM certificats WHERE sha256=?", (sha,)).fetchone()
    if row and (cid is None or row[0] == cid):
        rec = certificat(row[0])
        return {"verdict": "identique", "message": "Fichier identique, bit à bit, au fichier labellisé.",
                "certificat": _public(rec), "signature_valide": _sig_ok(rec)}

    media, im, duree = _lire_media(raw, pcm)
    candidats = [cid] if cid else _rechercher(im, media, CANDIDATS_SON if media == "son" else 1)
    cid = candidats[0] if candidats else None
    rec = certificat(cid) if cid else None
    if rec is None or rec["version"] not in VERSIONS:
        return {"verdict": "inconnu", "message": "Aucun certificat correspondant dans le registre."}
    V = VERSIONS[rec["version"]]
    if V["media"] != media:
        return {"verdict": "inconnu", "message": f"Ce certificat concerne un fichier de type « {V['media']} », "
                                                 f"pas « {media} »."}
    sch = V["schema"]
    ref = unpack(rec["empreinte"], sch)
    x, params, acc_grossier = aligner(im, ref, sch)
    q = fingerprint(x, sch)
    taux = taux_par_niveau(ref, q)
    acc_fin = np.mean([taux[("moyenne", 3)][0], taux[("moyenne", 4)][0]])
    s_g, s_f = V["inconnu"]
    if acc_grossier < s_g or acc_fin < s_f:
        m = _montage_son(im, duree, candidats) if media == "son" else None
        if m:
            return _reponse_montage(im, duree, *m)
        return {"verdict": "inconnu",
                "message": "Le contenu ne correspond pas assez au certificat le plus proche.",
                "proximite": round(float(acc_grossier), 3)}
    valides = rogne = None
    if media == "son":
        valides, r0, r1 = son.colonnes_valides(params)
        rogne = (r0, r1)
        scores = son.scores_temporels(ref, q, sch, valides)
    else:
        scores = scores_par_canal(ref, q, sch)
    alertes = {c: round(scores[c], 3) for c, s in V["seuils"].items() if scores[c] > s}
    if media == "son" and not alertes:
        # rien d'anormal fenêtre par fenêtre : reste à exclure une coupe ou une insertion.
        # (S'il y a déjà une alerte, son explication est gardée : un remplacement peut
        # ressembler à une petite insertion ; voir resultats/coupes.txt.)
        m = _montage_son(im, duree, [cid])
        if m:
            return _reponse_montage(im, duree, *m)
    carte, _ = carte_pixels(ref, q, sch)
    prof = profondeur_authenticite({l: v for (c, l), v in taux.items() if c == "moyenne"})
    out = {"certificat": _public(rec), "signature_valide": _sig_ok(rec),
           "profondeur_authenticite": prof, "profondeur_max": 4,
           "accord_par_niveau": {f"{c}/{l}": round(v[0], 3) for (c, l), v in taux.items()},
           "scores_canaux": {c: round(s, 3) for c, s in scores.items()}, "seuils": V["seuils"],
           "recalage": {"dx": params[0], "dy": params[1], "sx": params[2], "sy": params[3], "rotation": params[4]},
           "carte": _carte_png(x, carte, son._profil(ref, q, sch) if media == "son" else None),
           "media": media}
    note = ""
    if media == "son":
        out["duree_s"] = round(duree, 2)
        # rognage en secondes de l'original ≈ fraction x durée de la copie / part visible
        vis = max(1e-6, 1 - rogne[0] - rogne[1])
        r0s, r1s = rogne[0] * duree / vis, rogne[1] * duree / vis
        if max(r0s, r1s) >= 0.2:
            out["rognage_s"] = [round(r0s, 1), round(r1s, 1)]
            note = (f" La copie est plus courte que l'original : environ {r0s:.1f} s en moins au début "
                    f"et {r1s:.1f} s à la fin (ces parties ne sont pas contrôlées).")
    if alertes:
        msg = "Retouche localisée détectée (zones en orange)."
        if media == "son":
            t0, t1 = son.zone_temporelle(ref, q, sch, duree, params, valides)
            out["zone_temps_s"] = [round(t0, 1), round(t1, 1)]
            msg = (f"Montage détecté, vers {t0:.1f} s – {t1:.1f} s (zones en orange ; "
                   f"le temps va de gauche à droite, les aigus sont en haut).")
        out.update(verdict="retouche", message=msg + note, alertes=alertes)
    else:
        quoi = ("compression, conversion, volume, léger rognage…" if media == "son"
                else "compression, redimensionnement, léger recadrage…")
        out.update(verdict="authentique",
                   message=f"Copie compatible avec le certificat. Aucune retouche locale détectée "
                           f"(transformations possibles : {quoi})." + note)
    return out


def _sig_ok(rec):
    try:
        _SK.public_key().verify(base64.b64decode(rec["signature"]), _canon(rec))
        return True
    except Exception:
        return False


def stats():
    with _db() as c:
        n = c.execute("SELECT COUNT(*) FROM certificats").fetchone()[0]
    return {"certificats": n, "version_courante": " + ".join(VERSION_COURANTE.values()),
            "versions": {k: v["decrit"] for k, v in VERSIONS.items()}}
