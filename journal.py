"""Journal horodaté des événements de la simulation."""

import csv
from datetime import datetime

FIELDS = ["time", "action", "file_id", "result"]

# Noms affichés à l'écran (le fichier CSV garde les codes internes).
ACTION_LABELS = {
    "début": "Début",
    "lecture_profil": "Lecture du profil",
    "blocage": "Blocage",
    "restauration": "Restauration",
    "fin": "Fin",
}
ID_LABELS = {
    "credentials": "identifiants",
    "cookies": "cookies",
    "history": "historique",
}


def log_event(journal: list[dict], action: str, file_id: str, result: str) -> None:
    """Ajoute un événement au journal avec l'heure actuelle (à la milliseconde)."""
    journal.append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
        "action": action,
        "file_id": file_id,
        "result": result,
    })


def format_journal(journal: list[dict]) -> str:
    """Retourne le journal sous forme de tableau, une ligne par événement."""
    lines = [
        f"{'Heure':<12} | {'Action':<17} | {'Élément':<12} | Résultat",
        "-" * 90,
    ]
    for event in journal:
        action = ACTION_LABELS.get(event["action"], event["action"])
        item = ID_LABELS.get(event["file_id"], event["file_id"])
        lines.append(
            f"{event['time'][11:]:<12} | {action:<17} | "
            f"{item:<12} | {event['result']}"
        )
    return "\n".join(lines)


def export_journal(journal: list[dict], path: str) -> None:
    """Exporte le journal en CSV (lisible dans Excel, accents compris)."""
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(journal)