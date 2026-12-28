"""Registre en mémoire des fichiers fictifs et de leurs états."""

AVAILABLE = "disponible"
BLOCKED = "bloqué"


def create_registry(file_ids: list[str]) -> dict[str, str]:
    """Crée le registre : tous les fichiers commencent à l'état disponible."""
    return {file_id: AVAILABLE for file_id in file_ids}


def block_file(registry: dict[str, str], file_id: str) -> bool:
    """Bloque un fichier. Retourne True seulement si l'état a vraiment changé."""
    if registry.get(file_id) != AVAILABLE:
        return False  # déjà bloqué ou identifiant inconnu : aucun changement
    registry[file_id] = BLOCKED
    return True


def restore_file(registry: dict[str, str], file_id: str) -> bool:
    """Restaure un fichier. Retourne True seulement si l'état a vraiment changé."""
    if registry.get(file_id) != BLOCKED:
        return False
    registry[file_id] = AVAILABLE
    return True


def unavailable_count(registry: dict[str, str]) -> int:
    """Compte les fichiers distincts bloqués (pas les tentatives)."""
    return sum(1 for state in registry.values() if state == BLOCKED)