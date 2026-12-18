from pydantic import BaseModel


class Clinique(BaseModel):
    nom: str
    adresse: str
    telephone: str
