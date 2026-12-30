"""Prétraitement et analyse des descriptions."""
import html
import re
from collections import Counter

MOTS_VIDES = {
    "le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "en", "à", "au",
    "aux", "pour", "avec", "sans", "sur", "dans", "par", "ce", "cette", "ces",
    "est", "sont", "son", "sa", "ses", "qui", "que", "plus", "très",
}


def nettoyer(texte: str) -> str:
    """Retire les balises HTML et les espaces inutiles."""
    texte = re.sub(r"<[^>]+>", " ", html.unescape(texte))
    return re.sub(r"\s+", " ", texte).strip()


def analyser(texte: str) -> dict:
    propre = nettoyer(texte)
    mots = re.findall(r"[^\W\d_]+", propre.lower())
    utiles = [m for m in mots if len(m) > 2 and m not in MOTS_VIDES]
    return {
        "texte_nettoye": propre,
        "nombre_de_mots": len(mots),
        "mots_cles": [m for m, _ in Counter(utiles).most_common(5)],
    }
