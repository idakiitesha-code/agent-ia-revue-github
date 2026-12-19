"""
Génère un rapport HTML lisible à partir du fichier JSON produit par l'agent IA.
Récupère aussi les validations (approuvé/refusé) depuis les commentaires GitHub.
Usage : python3 lire_rapport.py reports/pr_X.json
"""
import json
import os
import re
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv
load_dotenv()


def recuperer_validations_github(pr_number):
    """Lit les commentaires de la PR et extrait les validations enregistrées par l'agent."""
    token = os.getenv("GITHUB_TOKEN")
    repo  = os.getenv("GITHUB_REPOSITORY", "idakiitesha-code/agent-ia-revue-github")
    if not token:
        print("⚠️  GITHUB_TOKEN absent — validations non récupérées.")
        return []

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    validations = []
    page = 1
    while True:
        resp = requests.get(url, headers=headers, params={"per_page": 100, "page": page}, timeout=15)
        if resp.status_code != 200:
            break
        commentaires = resp.json()
        if not commentaires:
            break
        for c in commentaires:
            corps = c.get("body", "")
            # Cherche les commentaires de confirmation postés par traiter_validation.py
            if "Validation enregistrée" in corps:
                # Extraire correction_id
                cid_match = re.search(r'Correction\s*#(\d+)', corps)
                # Extraire décision
                if "approuvée" in corps:
                    decision = "approuvé"
                elif "refusée" in corps:
                    decision = "refusé"
                else:
                    continue
                # Extraire auteur
                auteur_match = re.search(r'@(\S+)\*\*\s+a\s+\*\*', corps)
                auteur = auteur_match.group(1) if auteur_match else c.get("user", {}).get("login", "?")
                validations.append({
                    "correction_id": cid_match.group(1) if cid_match else "?",
                    "decision": decision,
                    "par": auteur,
                })
        if len(commentaires) < 100:
            break
        page += 1
    return validations


def generer_html(rapport):
    pr          = rapport.get("pull_request", {})
    analyses    = rapport.get("analyses", {})
    bandit      = analyses.get("bandit", {})
    ruff        = analyses.get("ruff", {})
    validations = rapport.get("validations_humaines", [])

    findings_b = bandit.get("findings", {})
    problemes  = findings_b.get("results", []) if isinstance(findings_b, dict) else []
    violations = ruff.get("findings", []) if isinstance(ruff.get("findings"), list) else []

    approuvees = [v for v in validations if v.get("decision") == "approuvé"]
    refusees   = [v for v in validations if v.get("decision") == "refusé"]
    en_attente = max(0, len(problemes) + len(violations) - len(validations))

    # ── Tableau sécurité ──
    lignes_bandit = ""
    for p in problemes:
        fichier = p.get("filename", "?").split("/")[-1]
        ligne   = p.get("line_number", "?")
        niveau  = p.get("issue_severity", "?")
        texte   = p.get("issue_text", "?")
        cwe     = p.get("issue_cwe", {}).get("id", "")
        cwe_str = f"CWE-{cwe}" if cwe else ""
        couleur = "#e74c3c" if niveau == "HIGH" else "#e67e22" if niveau == "MEDIUM" else "#f39c12"
        lignes_bandit += (
            f"<tr>"
            f"<td><code>{fichier}</code></td>"
            f"<td>ligne {ligne}</td>"
            f"<td><span style='color:{couleur};font-weight:bold'>{niveau}</span></td>"
            f"<td>{texte}</td>"
            f"<td style='color:#888'>{cwe_str}</td>"
            f"</tr>"
        )

    # ── Tableau qualité ──
    descriptions = {
        "F821": "Variable utilisée sans être déclarée — va provoquer une erreur à l'exécution",
        "F401": "Import non utilisé — peut être supprimé",
        "I001": "Imports mal triés — l'ordre recommandé est : standard, tiers, local",
        "E501": "Ligne trop longue (> 79 caractères)",
        "PLC0414": "Alias d'import identique au nom original — inutile",
    }
    lignes_ruff = ""
    for v in violations:
        fichier = v.get("filename", "?").split("/")[-1]
        ligne   = v.get("location", {}).get("row", "?")
        code    = v.get("code", "?")
        msg     = v.get("message", "?")
        expl    = descriptions.get(code, msg)
        fix     = (v.get("fix") or {}).get("message", "")
        fix_str = f"<span style='color:green'>✅ {fix}</span>" if fix else "<span style='color:orange'>⚠️ Correction manuelle</span>"
        lignes_ruff += (
            f"<tr>"
            f"<td><code>{fichier}</code></td>"
            f"<td>ligne {ligne}</td>"
            f"<td><code style='background:#f0f0f0;padding:2px 6px;border-radius:4px'>{code}</code></td>"
            f"<td>{expl}</td>"
            f"<td>{fix_str}</td>"
            f"</tr>"
        )

    # ── Tableau validations ──
    lignes_valid = ""
    for v in validations:
        dec    = v.get("decision", "?")
        par    = v.get("par", "?")
        cid    = v.get("correction_id", "?")
        emoji  = "✅" if dec == "approuvé" else "❌"
        couleur = "#27ae60" if dec == "approuvé" else "#e74c3c"
        lignes_valid += (
            f"<tr>"
            f"<td>Correction #{cid}</td>"
            f"<td style='color:{couleur};font-weight:bold'>{emoji} {dec.capitalize()}</td>"
            f"<td>@{par}</td>"
            f"</tr>"
        )
    if not lignes_valid:
        lignes_valid = "<tr><td colspan='3' style='color:#888;text-align:center'>Aucune validation enregistrée</td></tr>"

    # ── Statut global ──
    if not problemes and not violations:
        statut_html = "<div style='background:#27ae60;color:white;padding:12px 20px;border-radius:8px'>✅ Aucune erreur détectée — le code est propre !</div>"
    else:
        total = len(problemes) + len(violations)
        statut_html = f"<div style='background:#e74c3c;color:white;padding:12px 20px;border-radius:8px'>⚠️ {total} erreur(s) détectée(s) — validation humaine requise</div>"

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Rapport Agent IA — PR #{pr.get('number')}</title>
<style>
  body  {{ font-family:Arial,sans-serif; max-width:960px; margin:40px auto; padding:0 20px; color:#333; }}
  h1   {{ color:#2c3e50; border-bottom:3px solid #3498db; padding-bottom:10px; }}
  h2   {{ color:#2c3e50; margin-top:40px; }}
  table {{ width:100%; border-collapse:collapse; margin:16px 0; }}
  th   {{ background:#3498db; color:white; padding:10px 12px; text-align:left; }}
  td   {{ padding:9px 12px; border-bottom:1px solid #eee; vertical-align:top; }}
  tr:hover td {{ background:#f8f9fa; }}
  .badge-ok  {{ display:inline-block; padding:3px 10px; border-radius:12px; background:#d5f5e3; color:#1e8449; font-weight:bold; }}
  .badge-err {{ display:inline-block; padding:3px 10px; border-radius:12px; background:#fadbd8; color:#922b21; font-weight:bold; }}
  .info-box {{ background:#eaf4fb; border-left:4px solid #3498db; padding:12px 16px; border-radius:4px; margin:12px 0; }}
  code {{ background:#f0f0f0; padding:2px 5px; border-radius:3px; font-size:0.9em; }}
  .footer {{ margin-top:60px; color:#aaa; font-size:0.85em; border-top:1px solid #eee; padding-top:16px; }}
</style>
</head>
<body>

<h1>🤖 Rapport de l'Agent IA</h1>

<div class="info-box">
  <strong>Pull Request :</strong> #{pr.get('number')} — {pr.get('title', '')}<br>
  <strong>Branche :</strong> <code>{pr.get('head_branch', '?')}</code> → <code>{pr.get('base_branch', '?')}</code><br>
  <strong>Généré le :</strong> {rapport.get('generated_at', '?')}
</div>

{statut_html}

<h2>📊 Résumé</h2>
<table>
  <tr><th>Outil</th><th>Rôle</th><th>Résultat</th></tr>
  <tr>
    <td>🔴 Bandit</td>
    <td>Détection de failles de sécurité</td>
    <td>{'<span class="badge-err">' + str(len(problemes)) + ' faille(s)</span>' if problemes else '<span class="badge-ok">✅ Aucune faille</span>'}</td>
  </tr>
  <tr>
    <td>🟡 Ruff</td>
    <td>Qualité et style du code</td>
    <td>{'<span class="badge-err">' + str(len(violations)) + ' problème(s)</span>' if violations else '<span class="badge-ok">✅ Aucun problème</span>'}</td>
  </tr>
</table>

<h2>🔴 Failles de sécurité (Bandit)</h2>
{'<table><tr><th>Fichier</th><th>Localisation</th><th>Sévérité</th><th>Problème détecté</th><th>Référence</th></tr>' + lignes_bandit + '</table>' if problemes else '<div class="info-box">✅ Aucune faille de sécurité détectée.</div>'}

<h2>🟡 Problèmes de qualité (Ruff)</h2>
{'<table><tr><th>Fichier</th><th>Localisation</th><th>Code</th><th>Explication</th><th>Correction</th></tr>' + lignes_ruff + '</table>' if violations else '<div class="info-box">✅ Aucun problème de qualité détecté.</div>'}

<h2>✋ Validations humaines</h2>
<table>
  <tr><th>Correction</th><th>Décision</th><th>Validé par</th></tr>
  {lignes_valid}
</table>
<div class="info-box">
  ✅ Approuvées : <strong>{len(approuvees)}</strong> &nbsp;|&nbsp;
  ❌ Refusées : <strong>{len(refusees)}</strong> &nbsp;|&nbsp;
  ⏳ En attente : <strong>{en_attente}</strong>
</div>

<h2>🛡️ Garanties de sécurité de l'agent</h2>
<table>
  <tr><th>Garantie</th><th>Statut</th></tr>
  <tr><td>Tests du dépôt exécutés automatiquement</td><td><span class="badge-ok">❌ Non — protection</span></td></tr>
  <tr><td>Code non fiable exécuté</td><td><span class="badge-ok">❌ Non</span></td></tr>
  <tr><td>Fusion automatique sans validation</td><td><span class="badge-ok">❌ Non</span></td></tr>
  <tr><td>Validation humaine obligatoire</td><td><span class="badge-ok">✅ Oui</span></td></tr>
</table>

<div class="footer">
  Rapport généré automatiquement par l'Agent IA de revue de Pull Request.<br>
  Aucune modification n'a été appliquée automatiquement. La validation humaine est obligatoire.
</div>

</body>
</html>"""


def main():
    if len(sys.argv) < 2:
        rapports = list(Path("reports").glob("pr_*.json"))
        if not rapports:
            print("Usage : python3 lire_rapport.py reports/pr_X.json")
            sys.exit(1)
        rapport_path = max(rapports, key=os.path.getmtime)
        print(f"Rapport trouvé automatiquement : {rapport_path}")
    else:
        rapport_path = Path(sys.argv[1])

    with open(rapport_path, encoding="utf-8") as f:
        rapport = json.load(f)

    # Récupérer les validations depuis GitHub si absentes du JSON
    pr_number = rapport.get("pull_request", {}).get("number")
    if pr_number and not rapport.get("validations_humaines"):
        print(f"Récupération des validations depuis GitHub (PR #{pr_number})...")
        validations = recuperer_validations_github(pr_number)
        if validations:
            rapport["validations_humaines"] = validations
            print(f"  → {len(validations)} validation(s) récupérée(s)")
        else:
            print("  → Aucune validation trouvée sur GitHub")

    html = generer_html(rapport)

    output = rapport_path.with_suffix(".html")
    output.write_text(html, encoding="utf-8")
    print(f"✅ Rapport HTML généré : {output}")
    print(f"   Ouvre ce fichier dans ton navigateur pour le lire.")


if __name__ == "__main__":
    main()
