"""
Script appelé par GitHub Actions après l'analyse.
Lit le rapport JSON et poste un commentaire formaté sur la Pull Request.
"""
import os
import json
import glob
from dotenv import load_dotenv
load_dotenv()

from agent_review.github_client import GitHubClient

def construire_commentaire(rapport):
    pr      = rapport.get("pull_request", {})
    pr_num  = pr.get("number", "?")
    pr_titre = pr.get("title", "")
    analyses = rapport.get("analyses", {})
    bandit   = analyses.get("bandit", {})
    ruff     = analyses.get("ruff", {})

    # ── Résultats Bandit ──
    findings_b = bandit.get("findings", {})
    problemes  = findings_b.get("results", []) if isinstance(findings_b, dict) else []

    # ── Résultats Ruff ──
    violations = ruff.get("findings", []) if isinstance(ruff.get("findings"), list) else []

    # ── Construction du commentaire Markdown ──
    lignes = [
        "## 🤖 Rapport de l'Agent IA — Revue automatique",
        "",
        f"**Pull Request :** #{pr_num} — {pr_titre}",
        f"**Dépôt :** `{os.getenv('GITHUB_REPOSITORY', '?')}`",
        "",
        "---",
        "",
    ]

    # Section sécurité
    if bandit.get("reason"):
        lignes += [
            "### 🔵 Analyse de sécurité (Bandit)",
            f"> {bandit['reason']}",
            "",
        ]
    elif problemes:
        lignes += [
            f"### 🔴 Analyse de sécurité (Bandit) — {len(problemes)} faille(s) détectée(s)",
            "",
        ]
        for p in problemes:
            fichier = p.get('filename', '?').split('/')[-1]
            ligne   = p.get('line_number', '?')
            niveau  = p.get('issue_severity', '?')
            texte   = p.get('issue_text', '?')
            cwe     = p.get('issue_cwe', {}).get('id', '')
            cwe_str = f" · CWE-{cwe}" if cwe else ""
            infos   = p.get('more_info', '')
            code    = p.get('code', '')
            lignes += [
                f"#### `{fichier}` — ligne {ligne}",
                f"- **Sévérité :** `{niveau}`{cwe_str}",
                f"- **Problème :** {texte}",
                f"- **Référence :** [{infos}]({infos})" if infos else "",
                "",
                "**Correction suggérée :**",
                "```python",
                "# AVANT (vulnérable)",
                "return hashlib.sha1(string)" if "sha1" in texte.lower() else "# voir la référence Bandit",
                "",
                "# APRÈS (sécurisé)",
                "return hashlib.sha256(string)" if "sha1" in texte.lower() else "# voir la référence Bandit",
                "```",
                "",
            ]
    else:
        lignes += [
            "### ✅ Analyse de sécurité (Bandit)",
            "> Aucune faille détectée.",
            "",
        ]

    # Section qualité
    if ruff.get("reason"):
        lignes += [
            "### 🔵 Qualité du code (Ruff)",
            f"> {ruff['reason']}",
            "",
        ]
    elif violations:
        lignes += [
            f"### 🟡 Qualité du code (Ruff) — {len(violations)} problème(s) détecté(s)",
            "",
            "| Fichier | Ligne | Code | Problème | Correction disponible |",
            "|---------|-------|------|----------|-----------------------|",
        ]
        for v in violations:
            fichier = v.get('filename', '?').split('/')[-1]
            ligne   = v.get('location', {}).get('row', '?')
            code    = v.get('code', '?')
            msg     = v.get('message', '?')
            fix     = (v.get('fix') or {}).get('message', '')
            fix_str = f"✅ {fix}" if fix else "❌ Manuelle"
            lignes.append(f"| `{fichier}` | {ligne} | `{code}` | {msg} | {fix_str} |")
        lignes += [
            "",
            "> 💡 Les corrections automatiques peuvent être appliquées avec `ruff check --fix .`",
            "",
        ]
    else:
        lignes += [
            "### ✅ Qualité du code (Ruff)",
            "> Aucun problème détecté.",
            "",
        ]

    # Section tests
    lignes += [
        "### 🔵 Vérification des tests",
        "",
        "> ⚠️ L'agent ne peut pas exécuter les tests du dépôt dans cet environnement.",
        "> Il est recommandé de vérifier que la suite de tests passe après cette PR.",
        "",
        "```bash",
        "# Commande suggérée pour l'auteur de la PR",
        "pytest tests/ -v",
        "```",
        "",
    ]

    # Section IA
    ai = rapport.get("ai_review", {})
    if ai.get("enabled"):
        summary = ai.get("summary", "")
        lignes += [
            "### 🧠 Synthèse IA (OpenAI)",
            "",
            summary,
            "",
        ]
    else:
        lignes += [
            "### 🧠 Synthèse IA",
            "> Désactivée — ajouter `OPENAI_API_KEY` dans les secrets GitHub pour l'activer.",
            "",
        ]

    # Pied de page
    lignes += [
        "---",
        "",
        "> **Note :** Ce rapport est généré automatiquement par l'Agent IA à chaque Push sur cette PR.",
        "> Aucune modification n'a été appliquée automatiquement. La validation humaine est requise.",
    ]

    return "\n".join(lignes)


def main():
    pr_number = int(os.getenv("PR_NUMBER", "0"))
    if not pr_number:
        print("PR_NUMBER non défini, abandon.")
        return

    # Chercher le rapport généré par main.py
    rapports = glob.glob(f"reports/pr_{pr_number}.json")
    if not rapports:
        print(f"Aucun rapport trouvé pour la PR #{pr_number}")
        return

    with open(rapports[0], encoding="utf-8") as f:
        rapport = json.load(f)

    commentaire = construire_commentaire(rapport)

    github = GitHubClient()
    github.publish_comment(pr_number, commentaire)
    print(f"✅ Commentaire posté sur la PR #{pr_number}")


if __name__ == "__main__":
    main()
