"""Couche présentation : les routes HTTP.

Une route lit la requête, la valide avec un schéma Pydantic, appelle un service et renvoie
la réponse. Elle ne contient aucune règle de gestion et n'accède jamais directement à la base.
"""
