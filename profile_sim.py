"""Lecture simulée d'un profil navigateur fictif."""

import json

from journal import log_event

CATEGORIES = ("credentials", "cookies", "history")


def load_scenario(path: str) -> dict:
    """Charge un scénario fictif depuis un fichier JSON."""
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def count_entries(profile: dict) -> dict[str, int]:
    """Compte les entrées de chaque catégorie. Une catégorie absente vaut 0."""
    return {category: len(profile.get(category, [])) for category in CATEGORIES}


def missing_categories(profile: dict) -> list[str]:
    """Liste les catégories absentes du profil."""
    return [category for category in CATEGORIES if category not in profile]


def simulate_profile_read(profile: dict, journal: list[dict]) -> dict[str, int]:
    """Simule la lecture du profil et enregistre une ligne de journal par catégorie."""
    counts = count_entries(profile)
    for category in CATEGORIES:
        if category in profile:
            result = f"{counts[category]} entrées traitées"
        else:
            result = "catégorie absente"
        log_event(journal, "lecture_profil", category, result)
    return counts