"""Couche d'accès aux données : les requêtes SQLAlchemy.

Un repository lit et écrit les tables, sans règle métier. Toutes les requêtes passent par
l'ORM : aucun SQL construit par concaténation de texte (protection contre l'injection SQL).
"""
