"""
Déclenché par GitHub Actions quand une issue avec label 'approuver' ou 'rejeter' est créée.
Le titre de l'issue contient 'correction_id' et 'PR #N'.
"""
import glob
import json
import os
import re

from dotenv import load_dotenv

load_dotenv()

from agent_review.github_client import GitHubClient


def main():
    issue_title  = os.getenv("ISSUE_TITLE", "").strip()
    issue_body   = os.getenv("ISSUE_BODY", "").strip()
    issue_labels = os.getenv("ISSUE_LABELS", "").lower()
    opener       = os.getenv("ISSUE_OPENER", "quelqu'un")
    issue_number = os.getenv("ISSUE_NUMBER", "")

    # ── Déterminer la décision depuis le label ──
    if "approuver" in issue_labels:
        decision = "approuvé"
        emoji    = "✅"
        message  = "approuvée"
    elif "rejeter" in issue_labels:
        decision = "refusé"
        emoji    = "❌"
        message  = "refusée"
    else:
        print("Aucun label de validation détecté, abandon.")
        return

    # ── Extraire pr_number et correction_id depuis le titre ou le corps ──
    pr_match = re.search(r'PR\s*#?(\d+)', issue_title, re.IGNORECASE)
    if not pr_match:
        pr_match = re.search(r'pr_number[:\s]+(\d+)', issue_body, re.IGNORECASE)
    if not pr_match:
        print("Impossible de trouver le numéro de PR dans le titre de l'issue.")
        return
    pr_number = int(pr_match.group(1))

    # Essayer d'abord le motif du titre généré : "correction N PR #M"
    correction_match = re.search(r'\bcorrection\s+(\d+)\b', issue_title, re.IGNORECASE)
    if not correction_match:
        # Fallback : chercher "correction_id: N" dans titre + corps
        correction_match = re.search(r'correction[_\s]+id[:\s]+(\d+)', issue_title + " " + issue_body, re.IGNORECASE)
    correction_id = correction_match.group(1) if correction_match else "?"

    print(f"Décision : {decision} | Correction : {correction_id} | PR : #{pr_number} | Par : {opener}")

    github = GitHubClient()

    # ── Fermer l'issue automatiquement ──
    if issue_number:
        try:
            github.close_issue(int(issue_number))
            print(f"Issue #{issue_number} fermée automatiquement.")
        except Exception as e:
            print(f"Impossible de fermer l'issue : {e}")

    # ── Charger le rapport existant ──
    rapports = glob.glob(f"reports/pr_{pr_number}.json")
    rapport  = {}
    if rapports:
        with open(rapports[0], encoding="utf-8") as f:
            rapport = json.load(f)

    # ── Enregistrer la décision dans le rapport ──
    if "validations_humaines" not in rapport:
        rapport["validations_humaines"] = []

    rapport["validations_humaines"].append({
        "correction_id" : correction_id,
        "decision"      : decision,
        "par"           : opener,
        "issue_title"   : issue_title,
    })

    toutes     = rapport["validations_humaines"]
    approuvees = [v for v in toutes if v["decision"] == "approuvé"]
    refusees   = [v for v in toutes if v["decision"] == "refusé"]

    if rapports:
        with open(rapports[0], "w", encoding="utf-8") as f:
            json.dump(rapport, f, ensure_ascii=False, indent=2)
        print(f"Rapport mis à jour : {rapports[0]}")

    # ── Calculer total propositions ──
    findings_b = rapport.get("analyses", {}).get("bandit", {}).get("findings", {})
    problemes  = findings_b.get("results", []) if isinstance(findings_b, dict) else []
    violations = rapport.get("analyses", {}).get("ruff", {}).get("findings", []) or []
    total_propositions = len(problemes) + len(violations)

    # ── Poster la confirmation sur la PR ──
    commentaire = "\n".join([
        f"## {emoji} Validation enregistrée — Correction #{correction_id}",
        "",
        f"**@{opener}** a **{message}** la correction n°{correction_id}.",
        "",
        "---",
        "",
        "### 📊 État des validations sur cette PR",
        "",
        "| Statut | Nombre |",
        "|--------|--------|",
        f"| ✅ Approuvées | {len(approuvees)} |",
        f"| ❌ Refusées   | {len(refusees)} |",
        f"| ⏳ En attente | {max(0, total_propositions - len(toutes))} |",
        "",
    ])

    if len(toutes) >= total_propositions > 0:
        rapport_path = rapports[0] if rapports else f"reports/pr_{pr_number}.json"
        commentaire += "\n".join([
            "---",
            "",
            "## 🏁 Toutes les propositions ont été traitées !",
            "",
            f"**Résultat final :** {len(approuvees)} correction(s) approuvée(s), {len(refusees)} refusée(s).",
            "",
        ])

        if approuvees:
            commentaire += "\n".join([
                "### 📥 Appliquer les corrections approuvées",
                "",
                "**Étape 1 — Corrections de style automatiques (Ruff) :**",
                "```bash",
                "ruff check --fix .",
                "```",
                "",
                "**Étape 2 — Corrections manuelles :**",
                "Applique dans ton éditeur les corrections de sécurité indiquées dans les propositions approuvées ci-dessus.",
                "",
                "**Étape 3 — Commiter et pousser :**",
                "```bash",
                "git add -A",
                "git commit -m 'fix: corrections approuvées par l agent IA'",
                "git push",
                "```",
                "",
                "### 📦 Télécharger le rapport complet",
                "",
                f"> Le rapport JSON est disponible dans les artefacts GitHub Actions sous le nom **`rapport-pr-{pr_number}`**.",
                "",
            ])

        commentaire += "\n> L'agent IA a terminé son travail. Merci pour ta validation !"

    github.publish_comment(pr_number, commentaire)
    print(f"✅ Confirmation postée sur la PR #{pr_number}")


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        # Tests inline : vérifie que les regex correspondent au format réel du titre
        _titre_test = "APPROUVER correction 1 PR #5"

        _cid_match = re.search(r'\bcorrection\s+(\d+)\b', _titre_test, re.IGNORECASE)
        assert _cid_match and _cid_match.group(1) == "1", \
            f"correction_id: attendu '1', obtenu {_cid_match.group(1) if _cid_match else None!r}"
        print(f"[OK] correction_id extrait : {_cid_match.group(1)!r}")

        _pr_match = re.search(r'PR\s*#?(\d+)', _titre_test, re.IGNORECASE)
        assert _pr_match and _pr_match.group(1) == "5", \
            f"pr_number: attendu '5', obtenu {_pr_match.group(1) if _pr_match else None!r}"
        print(f"[OK] pr_number extrait    : {_pr_match.group(1)!r}")

        print("Tous les tests inline sont passés.")
    else:
        main()
