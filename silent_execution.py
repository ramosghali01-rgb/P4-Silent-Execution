"""Simulation fictive d'un incident de rançongiciel, entièrement en mémoire.

Usage : python silent_execution.py scenarios/scenario1.json
"""

import json
import os
import sys

from journal import ID_LABELS, export_journal, format_journal, log_event
from profile_sim import load_scenario, missing_categories, simulate_profile_read
from registry import (
    AVAILABLE,
    block_file,
    create_registry,
    restore_file,
    unavailable_count,
)


def log_block(registry: dict, journal: list[dict], file_id: str) -> bool:
    """Tente de bloquer un fichier et enregistre le résultat réel dans le journal."""
    changed = block_file(registry, file_id)
    if changed:
        result = "changement d'état : disponible -> bloqué"
    else:
        result = "aucun changement (déjà bloqué ou inconnu)"
    log_event(journal, "blocage", file_id, result)
    return changed


def log_restore(registry: dict, journal: list[dict], file_id: str) -> bool:
    """Tente de restaurer un fichier et enregistre le résultat réel dans le journal."""
    changed = restore_file(registry, file_id)
    if changed:
        result = "changement d'état : bloqué -> disponible"
    else:
        result = "aucun changement (déjà disponible ou inconnu)"
    log_event(journal, "restauration", file_id, result)
    return changed


def run_simulation(scenario: dict) -> dict:
    """Rejoue l'incident fictif : lecture du profil, blocage, puis restauration."""
    journal = []
    registry = create_registry(scenario["files"])
    log_event(journal, "début", "-", f"{len(registry)} fichiers fictifs disponibles")

    counts = simulate_profile_read(scenario["profile"], journal)

    before = unavailable_count(registry)
    for file_id in scenario["files"]:
        log_block(registry, journal, file_id)
    after_incident = unavailable_count(registry)

    for file_id in scenario["files"]:
        log_restore(registry, journal, file_id)
    after_restore = unavailable_count(registry)

    restored_ok = all(state == AVAILABLE for state in registry.values())
    log_event(journal, "fin", "-", "simulation terminée")

    return {
        "name": scenario.get("name", "sans nom"),
        "counts": counts,
        "missing": missing_categories(scenario["profile"]),
        "total_files": len(registry),
        "before": before,
        "after_incident": after_incident,
        "after_restore": after_restore,
        "restored_ok": restored_ok,
        "journal": journal,
    }


def format_report(result: dict, scenario_path: str, export_path: str) -> str:
    """Construit le rapport affiché dans le terminal."""
    total = result["total_files"]
    line = "=" * 64
    thin = "-" * 64

    profile_lines = []
    for category, number in result["counts"].items():
        note = "  (catégorie absente)" if category in result["missing"] else ""
        name = ID_LABELS[category].capitalize()
        profile_lines.append(f"  {name:<14}: {number}{note}")

    def state_line(label: str, blocked: int) -> str:
        return f"  {label:<20}{total - blocked:>12}{blocked:>10}"

    restored = "OUI" if result["restored_ok"] else "NON"
    return "\n".join([
        line,
        "SILENT EXECUTION : SIMULATION FICTIVE D'UN RANÇONGICIEL".center(64),
        line,
        f"Scénario : {result['name']}",
        f"Fichier  : {os.path.basename(scenario_path)}",
        "",
        "1. Lecture du profil navigateur fictif (nombre d'entrées)",
        thin,
        *profile_lines,
        "",
        "2. État des fichiers fictifs",
        thin,
        f"  {'Étape':<20}{'Disponibles':>12}{'Bloqués':>10}",
        state_line("Avant l'incident", result["before"]),
        state_line("Pendant l'incident", result["after_incident"]),
        state_line("Après restauration", result["after_restore"]),
        "",
        "3. Bilan",
        thin,
        f"  Retour à l'état initial : {restored}",
        f"  Événements journalisés  : {len(result['journal'])}",
        f"  Journal exporté         : {export_path}",
        line,
    ])


def describe_error(error: Exception) -> str:
    """Traduit une erreur technique en message clair pour l'utilisateur."""
    if isinstance(error, FileNotFoundError):
        return f"Fichier introuvable : {error.filename}"
    if isinstance(error, json.JSONDecodeError):
        return (f"Le scénario n'est pas un JSON valide "
                f"(ligne {error.lineno}, colonne {error.colno}).")
    if isinstance(error, KeyError):
        return f"Il manque la rubrique {error} dans le scénario."
    if isinstance(error, OSError):
        return (f"Impossible d'accéder au fichier : {error.filename}\n"
                "Vérifiez qu'il n'est pas ouvert dans Excel.")
    return "Le contenu du scénario n'a pas le format attendu."


SCENARIO_ERRORS = (OSError, KeyError, TypeError, AttributeError, ValueError)


def main() -> int:
    if len(sys.argv) != 2:
        print("Erreur : indiquez un seul fichier de scénario.")
        print("Utilisation : python silent_execution.py scenarios/scenario1.json")
        return 1

    scenario_path = sys.argv[1]
    base_name = os.path.splitext(os.path.basename(scenario_path))[0]
    export_path = f"journal_{base_name}.csv"
    try:
        result = run_simulation(load_scenario(scenario_path))
        export_journal(result["journal"], export_path)
    except SCENARIO_ERRORS as error:
        print(f"Erreur : {describe_error(error)}")
        return 1

    print(format_report(result, scenario_path, export_path))
    print()
    print("Journal des événements")
    print(format_journal(result["journal"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
