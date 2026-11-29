"""cantor_label — label d'authenticité par registre à adressage de Cantor (prototype image)."""
from .cantor import CantorAddressing
from .empreinte import fingerprint, normalize, Canal, Schema
from .registre import Registre
from .verif import verifier, taux_par_niveau, profondeur_authenticite, carte_alteration, carte_pixels
