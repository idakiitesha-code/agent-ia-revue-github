import json
from pathlib import Path
from datetime import datetime, timezone


def save_report(report, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)


def build_github_comment(report):
    pr = report["pull_request"]
    ai = report.get("ai_review", {})
    result = ai.get("result", {})
    summary = result.get("summary") or ai.get("summary", "Revue terminée.")
    lines = [
        "## Revue automatique de la Pull Request",
        f"**PR :** #{pr.get('number')} — {pr.get('title', '')}",
        "",
        summary,
        "",
        "### Résultats des contrôles",
    ]
    for tool, data in report.get("analyses", {}).items():
        if data.get("status") == "non_exécutable":
            lines.append(f"- **{tool} :** non exécuté — {data.get('reason')}")
        else:
            count = len(data.get("findings", []))
            lines.append(f"- **{tool} :** {count} constat(s) extrait(s) ; code retour {data.get('return_code')}")
    recs = result.get("recommendations", [])
    if recs:
        lines += ["", "### Recommandations"] + [f"- {r}" for r in recs[:10]]
    lines += [
        "", "> Rapport généré automatiquement. Vérification humaine requise.",
        "> Aucun test du dépôt n'a été exécuté et aucune fusion n'a été effectuée.",
    ]
    return "\n".join(lines)
