# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Serveur web de l'appli.  Lancer :  python -m uvicorn app.serveur:app --port 8000"""
import hmac, json, os
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse

from . import moteur

ROOT = Path(__file__).resolve().parent
HYPER = ROOT.parent / "hyperprompt" / "graphe.json"
MAX = 25 * 1024 * 1024

app = FastAPI(title="Cantor Label", version="0.1", docs_url=None, redoc_url=None, openapi_url=None)

# Code d'accès du pilote : si la variable CANTOR_CODE_ACCES est définie, toute l'API l'exige
# (en-tête X-Code-Acces). Sans elle (usage local), l'appli reste ouverte.
CODE = os.environ.get("CANTOR_CODE_ACCES", "")


@app.middleware("http")
async def _acces(request: Request, call_next):
    p = request.url.path
    if CODE and p.startswith("/api/") and p != "/api/acces":
        donne = request.headers.get("x-code-acces", "")
        if not hmac.compare_digest(donne.encode(), CODE.encode()):
            return JSONResponse({"detail": "Code d'accès manquant ou incorrect."}, status_code=401)
    return await call_next(request)


@app.get("/api/acces")
def api_acces():
    return {"code_requis": bool(CODE)}


async def _lire(f: UploadFile):
    raw = await f.read()
    if len(raw) > MAX:
        raise HTTPException(413, "Fichier trop volumineux (25 Mo max).")
    if not raw:
        raise HTTPException(400, "Fichier vide.")
    return raw


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


# « pcm » (facultatif) : pour un son, le navigateur envoie aussi sa conversion en WAV
# 16 kHz mono ; « fichier » reste l'original (c'est lui qu'on hache).
@app.post("/api/labelliser")
async def api_labelliser(fichier: UploadFile = File(...), titre: str = Form(""),
                         pcm: UploadFile | None = File(None)):
    raw = await _lire(fichier)
    p = await _lire(pcm) if pcm is not None else None
    try:
        return await run_in_threadpool(moteur.labelliser, raw, titre, p)
    except Exception as e:
        raise HTTPException(400, f"Fichier illisible : {e}")


@app.post("/api/verifier")
async def api_verifier(fichier: UploadFile = File(...), id: str = Form(""),
                       pcm: UploadFile | None = File(None)):
    raw = await _lire(fichier)
    p = await _lire(pcm) if pcm is not None else None
    try:
        return await run_in_threadpool(moteur.verifier, raw, id.strip() or None, p)
    except Exception as e:
        raise HTTPException(400, f"Vérification impossible : {e}")


@app.get("/api/certificat/{cid}")
def api_certificat(cid: str):
    rec = moteur.certificat(cid)
    if not rec:
        raise HTTPException(404, "Certificat inconnu.")
    return moteur._public(rec) | {"cle_publique": moteur.PUBLIC_PEM}


@app.get("/api/etat")
def api_etat():
    return moteur.stats()


@app.get("/api/hyperprompt")
def api_hyperprompt():
    return JSONResponse(json.loads(HYPER.read_text(encoding="utf-8")))
