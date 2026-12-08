"""Hachage des mots de passe avec bcrypt (BNF01) : aucun mot de passe n'est stocké en clair."""

import bcrypt


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verifier_mot_de_passe(mot_de_passe: str, empreinte: str) -> bool:
    return bcrypt.checkpw(mot_de_passe.encode("utf-8"), empreinte.encode("utf-8"))
