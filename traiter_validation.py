"""
Déclenché par GitHub Actions quand quelqu'un répond 'approuvé' ou 'refusé'
sur un commentaire de proposition de l'agent.
"""
import os
import json
import glob
from dotenv import load_dotenv
load_dotenv()

from agent_review.github_client import GitHubClient


def main():
    comment_body = os.getenv("COMMENT_BODY", "").lower().strip()
    pr_number    = int(os.getenv("PR_NUMBER", "0"))
    commenter    = os.getenv("COMMENTER", "quelqu'un")

    if not pr_number:
        print("PR_NUMBER non défini, abandon.")
        return

    github = GitHubClient()

    # ── Déterminer la décision ──
    if "approuvé" in comment_body:
        decision  = "approuvé"
        emoji     = "✅"
        message   = "approuvée"
    elif "refusé" in comment_body:
        decision  = "refusé"
        emoji     = "❌"
        message   = "refusée"
    else:
        print("Aucune décision détectée.")
        return

    print(f"Décision détectée : {decision} par {commenter} sur PR #{pr_number}")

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
        "decision"  : decision,
        "par"       : commenter,
        "commentaire": os.getenv("COMMENT_BODY", ""),
    })

    # Recalculer les compteurs
    toutes     = rapport["validations_humaines"]
    approuvees = [v for v in toutes if v["decision"] == "approuvé"]
    refusees   = [v for v in toutes if v["decision"] == "refusé"]

    # Sauvegarder
    if rapports:
        with open(rapports[0], "w", encoding="utf-8") as f:
            json.dump(rapport, f, ensure_ascii=False, indent=2)
        print(f"Rapport mis à jour : {rapports[0]}")

    # ── Poster la confirmation sur la PR ──
    pr_info = rapport.get("pull_request", {})
    total_propositions = len(rapport.get("analyses", {}).get("bandit", {}).get("findings", {}).get("results", [])) + \
                         len(rapport.get("analyses", {}).get("ruff", {}).get("findings", []) or [])

    commentaire = "\n".join([
        f"## {emoji} Validation enregistrée",
        "",
        f"**@{commenter}** a **{message}** cette correction.",
        "",
        "---",
        "",
        "### 📊 État des validations sur cette PR",
        "",
        f"| Statut | Nombre |",
        f"|--------|--------|",
        f"| ✅ Approuvées | {len(approuvees)} |",
        f"| ❌ Refusées   | {len(refusees)} |",
        f"| ⏳ En attente | {max(0, total_propositions - len(toutes))} |",
        "",
    ])

    # Si toutes les propositions ont été traitées, ajouter le résumé final
    if len(toutes) >= total_propositions and total_propositions > 0:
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
                "### ✅ Corrections approuvées à appliquer",
                "",
                "Pour appliquer les corrections Ruff automatiquement, l'auteur de la PR doit exécuter :",
                "```bash",
                "ruff check --fix .",
                "git add -A",
                "git commit -m 'fix: corrections approuvées par l agent IA'",
                "git push",
                "```",
                "",
                "Pour la faille de sécurité SHA1, modifier manuellement :",
                "```python",
                "# Remplacer",
                "hashlib.sha1(mdp.encode()).hexdigest()",
                "# Par",
                "hashlib.sha256(mdp.encode()).hexdigest()",
                "```",
                "",
            ])

        commentaire += "\n> L'agent IA a terminé son travail. Merci pour ta validation !"

    github.publish_comment(pr_number, commentaire)
    print(f"✅ Confirmation postée sur la PR #{pr_number}")


if __name__ == "__main__":
    main()
