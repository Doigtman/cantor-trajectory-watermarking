# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Jean Camille d'Ornano
"""Registre de l'organisme (« nous ») : il délivre le label et le vérifie.

Il ne garde pas une copie du signal mais une empreinte hiérarchique compacte
(quelques Ko), signée Ed25519, avec le SHA-256 du fichier original
(correspondance exacte = niveau maximal d'assurance).
"""
from __future__ import annotations
import base64, hashlib, json, time, uuid
from pathlib import Path
import numpy as np
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey)
from cryptography.hazmat.primitives import serialization

from .cantor import CantorAddressing
from .empreinte import fingerprint, pack, unpack, Schema


class Registre:
    """`schema` : un CantorAddressing (un seul canal « moyenne », clés = niveaux)
    ou un Schema multi-canal (clés = (canal, niveau))."""

    def __init__(self, root: str | Path, schema):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.legacy = not isinstance(schema, Schema)
        self.schema_or_addr = schema
        self.schema = Schema.of(schema)
        self.addr = self.schema.addr
        kp = self.root / "cle_privee_DEMO.pem"
        if kp.exists():
            self._sk = serialization.load_pem_private_key(kp.read_bytes(), None)
        else:
            self._sk = Ed25519PrivateKey.generate()
            kp.write_bytes(self._sk.private_bytes(
                serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption()))
        self.pk: Ed25519PublicKey = self._sk.public_key()
        self.records = {}
        for f in self.root.glob("*.json"):
            r = json.loads(f.read_text())
            self.records[r["id"]] = r

    def _params(self):
        # NB : dans un vrai déploiement, les partitions secrètes ne sont PAS
        # écrites dans l'enregistrement mais dérivées d'une clé maîtresse.
        return {"canaux": self.schema.params()}

    def enregistrer(self, image, raw_bytes: bytes | None = None, label=""):
        fp = fingerprint(image, self.schema_or_addr)
        blob = pack(fp)
        rec = {"id": uuid.uuid4().hex[:16], "label": label,
               "horodatage": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "params": self._params(),
               "sha256": hashlib.sha256(raw_bytes).hexdigest() if raw_bytes else None,
               "empreinte": base64.b64encode(blob).decode()}
        msg = json.dumps(rec, sort_keys=True).encode()
        rec["signature"] = base64.b64encode(self._sk.sign(msg)).decode()
        (self.root / f"{rec['id']}.json").write_text(json.dumps(rec, indent=1))
        self.records[rec["id"]] = rec
        return rec

    def signature_valide(self, rec) -> bool:
        r = {k: v for k, v in rec.items() if k != "signature"}
        try:
            self.pk.verify(base64.b64decode(rec["signature"]),
                           json.dumps(r, sort_keys=True).encode())
            return True
        except Exception:
            return False

    def empreinte(self, rec):
        return unpack(base64.b64decode(rec["empreinte"]), self.schema_or_addr)

    def rechercher(self, image, niveaux=(1, 2)):
        """Retrouve l'enregistrement le plus proche par les niveaux grossiers
        (ils servent d'index : c'est le système d'adresses qui fait la clé)."""
        q = fingerprint(image, self.schema_or_addr)
        c0 = self.schema.canaux[0].nom
        keys = list(niveaux) if self.legacy else [(c0, l) for l in niveaux]
        best, best_s = None, -1.0
        for rec in self.records.values():
            ref = self.empreinte(rec)
            s = np.mean([np.mean(q[k][0][ref[k][2]] == ref[k][0][ref[k][2]]) for k in keys])
            if s > best_s:
                best, best_s = rec, s
        return best, best_s
