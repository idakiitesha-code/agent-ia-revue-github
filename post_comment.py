"""
Script appelé par GitHub Actions après l'analyse.
Poste chaque correction comme une proposition individuelle sur la PR.
L'humain valide ou refuse via des boutons GitHub (issues pré-remplies).
"""
import os
import json
import glob
from dotenv import load_dotenv
load_dotenv()

from agent_review.github_client import GitHubClient

REPO = os.getenv("GITHUB_REPOSITORY", "idakiitesha-code/agent-ia-revue-github")


def _url_approuver(correction_id, pr_number):
    return (
        f"https://github.com/{REPO}/issues/new"
        f"?template=approuver_correction.yml"
        f"&labels=approuver"
        f"&title=APPROUVER+correction+{correction_id}+PR+%23{pr_number}"
        f"&body=correction_id%3A+{correction_id}%0Apr_number%3A+{pr_number}"
    )


def _url_rejeter(correction_id, pr_number):
    return (
        f"https://github.com/{REPO}/issues/new"
        f"?template=rejeter_correction.yml"
        f"&labels=rejeter"
        f"&title=REJETER+correction+{correction_id}+PR+%23{pr_number}"
        f"&body=correction_id%3A+{correction_id}%0Apr_number%3A+{pr_number}"
    )


def _boutons_validation(correction_id, pr_number):
    url_approuver = _url_approuver(correction_id, pr_number)
    url_rejeter   = _url_rejeter(correction_id, pr_number)
    return "\n".join([
        "---",
        "",
        "## 👇 Valider cette correction",
        "",
        "| Action | Lien |",
        "|--------|------|",
        f"| ✅ Approuver | [Cliquer ici pour approuver]({url_approuver}) |",
        f"| ❌ Rejeter | [Cliquer ici pour rejeter]({url_rejeter}) |",
        "",
        "> En cliquant, GitHub ouvre un formulaire pré-rempli. Il suffit de cliquer **Submit new issue**.",
    ])


def poster_rapport_global(github, pr_number, rapport):
    """Poste le commentaire de résumé global en haut de la PR."""
    pr       = rapport.get("pull_request", {})
    analyses = rapport.get("analyses", {})
    bandit   = analyses.get("bandit", {})
    ruff     = analyses.get("ruff", {})

    findings_b = bandit.get("findings", {})
    problemes  = findings_b.get("results", []) if isinstance(findings_b, dict) else []
    violations = ruff.get("findings", []) if isinstance(ruff.get("findings"), list) else []

    total = len(problemes) + len(violations)

    lignes = [
        "## 🤖 Agent IA — Revue automatique de la Pull Request",
        "",
        f"**PR :** #{pr.get('number')} — {pr.get('title', '')}",
        "",
        "---",
        "",
        "### 📋 Résumé de l'analyse",
        "",
        f"| Outil | Résultat |",
        f"|-------|----------|",
        f"| 🔴 Bandit (sécurité) | **{len(problemes)} faille(s) détectée(s)** |" if problemes else "| 🟢 Bandit (sécurité) | Aucune faille détectée |",
        f"| 🟡 Ruff (qualité) | **{len(violations)} problème(s) détecté(s)** |" if violations else "| 🟢 Ruff (qualité) | Aucun problème détecté |",
        "",
        "---",
        "",
        "### ✋ Validation humaine requise",
        "",
        f"L'agent a posté **{total} proposition(s)** de correction ci-dessous.",
        "Pour chaque proposition, clique sur l'un des deux boutons dans le commentaire.",
        "",
        "| Action | Résultat |",
        "|--------|----------|",
        "| ✅ Bouton Approuver | La correction est enregistrée comme validée |",
        "| ❌ Bouton Rejeter | La correction est ignorée |",
        "",
        "> Les réponses sont traitées automatiquement par l'agent.",
        "> Aucune modification n'est appliquée sans ta validation.",
        "",
        "---",
        "",
        "_Pour voir toutes les propositions, fais défiler les commentaires ci-dessous._",
    ]

    github.publish_comment(pr_number, "\n".join(lignes))
    print("✅ Résumé global posté")


def poster_propositions_individuelles(github, pr_number, rapport, head_sha):
    """Poste chaque correction comme un commentaire de PR avec boutons de validation."""
    analyses   = rapport.get("analyses", {})
    bandit     = analyses.get("bandit", {})
    ruff       = analyses.get("ruff", {})
    findings_b = bandit.get("findings", {})
    problemes  = findings_b.get("results", []) if isinstance(findings_b, dict) else []
    violations = ruff.get("findings", []) if isinstance(ruff.get("findings"), list) else []

    propositions = []

    # ── Propositions Bandit ──
    for p in problemes:
        fichier = p.get("filename", "").replace("./", "")
        ligne   = p.get("line_number", 1)
        niveau  = p.get("issue_severity", "?")
        texte   = p.get("issue_text", "?")
        cwe     = p.get("issue_cwe", {}).get("id", "")
        infos   = p.get("more_info", "")
        cwe_str = f" · CWE-{cwe}" if cwe else ""

        if "sha1" in texte.lower():
            avant  = "return hashlib.sha1(string)"
            apres  = "return hashlib.sha256(string)"
            detail = (
                "SHA1 est un algorithme de hachage cryptographiquement cassé depuis 2017. "
                "Il ne doit pas être utilisé pour des données sensibles."
            )
        else:
            avant  = "# voir le code original"
            apres  = "# voir la référence Bandit"
            detail = texte

        corps = "\n".join([
            f"### 🔴 Proposition de l'agent — Faille de sécurité [{niveau}]{cwe_str}",
            "",
            f"**Problème détecté :** {texte}",
            f"**Explication :** {detail}",
            "",
            "**Correction suggérée :**",
            "```python",
            f"# AVANT (vulnérable)",
            avant,
            "",
            f"# APRÈS (sécurisé)",
            apres,
            "```",
            "",
            f"> 📖 Référence : {infos}" if infos else "",
        ])
        propositions.append({"fichier": fichier, "ligne": ligne, "corps": corps})

    # ── Propositions Ruff ──
    for v in violations:
        fichier = v.get("filename", "").split("/")
        try:
            idx = next(i for i, p in enumerate(fichier) if p.endswith(".py") or "flask" in p or "src" in p)
            fichier = "/".join(fichier[idx:]) if not fichier[-1].endswith(".py") else fichier[-1]
        except StopIteration:
            fichier = fichier[-1]

        ligne = v.get("location", {}).get("row", 1)
        code  = v.get("code", "?")
        msg   = v.get("message", "?")
        fix   = v.get("fix") or {}
        fix_msg = fix.get("message", "")

        descriptions = {
            "I001": (
                "Les imports ne sont pas triés dans l'ordre standard Python.\n"
                "L'ordre correct est : 1) bibliothèque standard, 2) bibliothèques tierces, 3) imports locaux."
            ),
            "RUF100": "Une directive `# noqa` est présente mais inutile. Elle peut être supprimée.",
            "UP017": "Utilise `datetime.UTC` (Python 3.11+) plutôt que `datetime.timezone.utc`.",
            "PLC0414": "L'alias d'import est identique au nom original. `import X as X` → `import X`.",
            "E501": "La ligne est trop longue (> 79 caractères). Coupe-la pour améliorer la lisibilité.",
            "F401": "Import non utilisé. Supprime-le pour garder le code propre.",
        }
        detail = descriptions.get(code, msg)
        auto_fix = "✅ Correction automatique disponible" if fix_msg else "⚠️ Correction manuelle requise"

        corps = "\n".join([
            f"### 🟡 Proposition de l'agent — Qualité du code [{code}]",
            "",
            f"**Problème détecté :** {msg}",
            f"**Explication :** {detail}",
            f"**Statut :** {auto_fix}" + (f" — `{fix_msg}`" if fix_msg else ""),
            "",
            "> 💡 Pour appliquer toutes les corrections Ruff automatiquement :",
            "> ```bash",
            "> ruff check --fix .",
            "> ```",
        ])
        propositions.append({"fichier": fichier, "ligne": ligne, "corps": corps})

    # ── Poster chaque proposition comme commentaire de PR ──
    for i, prop in enumerate(propositions, 1):
        correction_id = i
        boutons = _boutons_validation(correction_id, pr_number)
        corps_complet = (
            f"**Fichier :** `{prop['fichier']}` — ligne {prop['ligne']}\n\n"
            f"{prop['corps']}\n\n"
            f"{boutons}"
        )
        try:
            github.publish_comment(pr_number, corps_complet)
            print(f"✅ Proposition {i}/{len(propositions)} postée — {prop['fichier']} ligne {prop['ligne']}")
        except Exception as e:
            print(f"❌ Erreur proposition {i}: {e}")

    if not propositions:
        github.publish_comment(pr_number,
            "## ✅ Agent IA — Aucune correction nécessaire\n\n"
            "Bandit et Ruff n'ont détecté aucun problème dans cette PR. Le code est propre !"
        )

    return len(propositions)


def main():
    pr_number = int(os.getenv("PR_NUMBER", "0"))
    if not pr_number:
        print("PR_NUMBER non défini, abandon.")
        return

    rapports = glob.glob(f"reports/pr_{pr_number}.json")
    if not rapports:
        print(f"Aucun rapport trouvé pour la PR #{pr_number}")
        return

    with open(rapports[0], encoding="utf-8") as f:
        rapport = json.load(f)

    head_sha = rapport.get("pull_request", {}).get("head_sha", "")
    github   = GitHubClient()

    # 1. Résumé global
    poster_rapport_global(github, pr_number, rapport)

    # 2. Propositions individuelles
    nb = poster_propositions_individuelles(github, pr_number, rapport, head_sha)
    print(f"✅ {nb} proposition(s) postée(s) sur la PR #{pr_number}")


if __name__ == "__main__":
    main()
