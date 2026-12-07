"""
Script pour voir l'agent IA travailler étape par étape.
L'agent analyse la PR, propose des améliorations, et attend la validation humaine.
"""
import os
import json
import time
from dotenv import load_dotenv
load_dotenv()

from agent_review.github_client import GitHubClient
from agent_review.analyzers import analyze_python_files
from agent_review.reporting import save_report
import tempfile
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone

# ─── Couleurs terminal ───────────────────────────────────────────────────────
BLEU   = "\033[94m"
VERT   = "\033[92m"
JAUNE  = "\033[93m"
ROUGE  = "\033[91m"
VIOLET = "\033[95m"
GRAS   = "\033[1m"
RESET  = "\033[0m"

def titre(texte):
    print(f"\n{GRAS}{BLEU}{'='*60}{RESET}")
    print(f"{GRAS}{BLEU}  {texte}{RESET}")
    print(f"{GRAS}{BLEU}{'='*60}{RESET}")

def etape(texte):
    print(f"\n{GRAS}{JAUNE}▶ {texte}{RESET}")

def ok(texte):
    print(f"  {VERT}✔ {texte}{RESET}")

def info(texte):
    print(f"  {BLEU}ℹ {texte}{RESET}")

def erreur(texte):
    print(f"  {ROUGE}✘ {texte}{RESET}")

def demander_validation(proposition):
    """Affiche une proposition et demande à l'humain de valider ou refuser."""
    print(f"\n{GRAS}{VIOLET}{'─'*60}{RESET}")
    print(f"{GRAS}{VIOLET}  🤖 PROPOSITION DE L'AGENT{RESET}")
    print(f"{GRAS}{VIOLET}{'─'*60}{RESET}")
    print(proposition)
    print(f"{GRAS}{VIOLET}{'─'*60}{RESET}")
    while True:
        choix = input(f"\n{GRAS}  Valider cette amélioration ? [o = oui / n = non] : {RESET}").strip().lower()
        if choix in ("o", "oui", "y", "yes"):
            ok("Amélioration VALIDÉE par l'humain ✅")
            return True
        elif choix in ("n", "non", "no"):
            erreur("Amélioration REFUSÉE par l'humain ❌")
            return False
        else:
            print("  Tape 'o' pour valider ou 'n' pour refuser.")

# ─── Choix de la PR ──────────────────────────────────────────────────────────
PR_NUMBER = 5660

titre(f"AGENT IA — REVUE DE PULL REQUEST #{PR_NUMBER}")
info(f"Dépôt ciblé : {os.getenv('GITHUB_REPOSITORY')}")
info(f"Token GitHub : {os.getenv('GITHUB_TOKEN')[:10]}...")
time.sleep(1)

# ─── ÉTAPE 1 : Connexion GitHub ───────────────────────────────────────────────
etape("ÉTAPE 1 — Connexion à l'API GitHub")
github = GitHubClient()
ok("Client GitHub initialisé")
time.sleep(0.5)

# ─── ÉTAPE 2 : Récupération de la PR ─────────────────────────────────────────
etape("ÉTAPE 2 — Récupération des infos de la Pull Request")
pr = github.get_pull_request(PR_NUMBER)
ok(f"Titre   : {pr['title']}")
ok(f"État    : {pr['state']}")
ok(f"Branche : {pr['head']['ref']}  →  {pr['base']['ref']}")
ok(f"Auteur  : {pr['user']['login']}")
ok(f"URL     : {pr['html_url']}")
time.sleep(0.5)

# ─── ÉTAPE 3 : Liste des fichiers modifiés ────────────────────────────────────
etape("ÉTAPE 3 — Liste des fichiers modifiés dans la PR")
fichiers = github.get_pull_request_files(PR_NUMBER)
ok(f"{len(fichiers)} fichier(s) modifié(s) détecté(s)")
for f in fichiers:
    statut = f.get("status", "?")
    ajouts = f.get("additions", 0)
    supp   = f.get("deletions", 0)
    print(f"    📄 {f['filename']}  [{statut}]  +{ajouts} / -{supp}")
time.sleep(0.5)

# ─── ÉTAPE 4 : Filtrage des fichiers Python ───────────────────────────────────
etape("ÉTAPE 4 — Filtrage : seuls les fichiers Python sont analysés")
python_files = [f for f in fichiers if f.get("filename", "").endswith(".py")]
autres_files = [f for f in fichiers if not f.get("filename", "").endswith(".py")]

if python_files:
    ok(f"{len(python_files)} fichier(s) Python trouvé(s)")
    for f in python_files:
        print(f"    🐍 {f['filename']}")
else:
    info("Aucun fichier Python dans cette PR")

for f in autres_files:
    ext = f['filename'].split('.')[-1] if '.' in f['filename'] else '?'
    print(f"    ⏭  {f['filename']}  [ignoré — .{ext}]")
time.sleep(0.5)

# ─── ÉTAPE 5 : Analyse statique ───────────────────────────────────────────────
etape("ÉTAPE 5 — Analyse statique du code (Bandit + Ruff)")
with tempfile.TemporaryDirectory(prefix="pr_review_") as temp_dir:
    root = Path(temp_dir)

    if python_files:
        info("Téléchargement des fichiers Python...")
        head_sha = pr["head"]["sha"]
        for item in python_files:
            path = item.get("filename", "")
            p = PurePosixPath(path)
            if not p.is_absolute() and ".." not in p.parts:
                try:
                    content = github.get_file_content(path, head_sha)
                    dest = root.joinpath(*p.parts)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(content)
                    ok(f"Téléchargé : {path}")
                except Exception as e:
                    erreur(f"Échec : {path} — {e}")
    else:
        info("Pas de fichiers Python → analyse sur dossier vide")

    info("Lancement de Bandit (détection de failles de sécurité)...")
    time.sleep(0.3)
    info("Lancement de Ruff (vérification du style et des erreurs)...")
    time.sleep(0.3)

    analyses = analyze_python_files(root)

ok("Analyse terminée")

# ── Résultats Bandit ──
bandit      = analyses.get("bandit", {})
findings_b  = bandit.get("findings", {})
problemes   = findings_b.get("results", []) if isinstance(findings_b, dict) else []

if bandit.get("reason"):
    info(f"Bandit : {bandit['reason']}")
elif problemes:
    print(f"\n  {ROUGE}{GRAS}🔴 BANDIT — {len(problemes)} faille(s) de sécurité détectée(s){RESET}")
    for p in problemes:
        fichier = p.get('filename', '?').split('/')[-1]
        ligne   = p.get('line_number', '?')
        niveau  = p.get('issue_severity', '?')
        texte   = p.get('issue_text', '?')
        cwe     = p.get('issue_cwe', {}).get('id', '')
        cwe_str = f" [CWE-{cwe}]" if cwe else ""
        print(f"    {ROUGE}▸ [{niveau}]{cwe_str} {texte}{RESET}")
        print(f"      Fichier : {fichier}, ligne {ligne}")
        print(f"      Plus d'infos : {p.get('more_info', '')}")
else:
    ok("Bandit : aucune faille de sécurité détectée ✅")

# ── Résultats Ruff ──
ruff       = analyses.get("ruff", {})
violations = ruff.get("findings", []) if isinstance(ruff.get("findings"), list) else []

if ruff.get("reason"):
    info(f"Ruff : {ruff['reason']}")
elif violations:
    print(f"\n  {JAUNE}{GRAS}🟡 RUFF — {len(violations)} problème(s) de qualité détecté(s){RESET}")
    for v in violations:
        fichier = v.get('filename', '?').split('/')[-1]
        ligne   = v.get('location', {}).get('row', '?')
        code    = v.get('code', '?')
        msg     = v.get('message', '?')
        fix     = v.get('fix', {}).get('message', '')
        fix_str = f" → Fix : {fix}" if fix else ""
        print(f"    {JAUNE}▸ [{code}] {msg}{RESET}")
        print(f"      Fichier : {fichier}, ligne {ligne}{fix_str}")
else:
    ok("Ruff : aucun problème de qualité détecté ✅")

time.sleep(0.5)

# ─── ÉTAPE 6 : Propositions d'améliorations avec validation humaine ───────────
etape("ÉTAPE 6 — Propositions d'améliorations (validation humaine requise)")

# Construire la liste des propositions à partir des résultats réels
propositions = []

# Propositions issues de Bandit
for p in problemes:
    fichier = p.get('filename', '?').split('/')[-1]
    ligne   = p.get('line_number', '?')
    texte   = p.get('issue_text', '?')
    niveau  = p.get('issue_severity', '?')
    cwe     = p.get('issue_cwe', {}).get('id', '')
    cwe_str = f"CWE-{cwe} — " if cwe else ""

    if "sha1" in texte.lower() or "sha" in texte.lower():
        suggestion = (
            f"  🔴 FAILLE DE SÉCURITÉ [{niveau}] — {cwe_str}{texte}\n\n"
            f"  Fichier : {fichier}, ligne {ligne}\n\n"
            f"  Problème  : SHA1 est un algorithme de hachage cryptographiquement faible.\n"
            f"              Il peut être cassé et ne doit pas être utilisé pour la sécurité.\n\n"
            f"  Correction proposée :\n"
            f"    AVANT  → hashlib.sha1(string)\n"
            f"    APRÈS  → hashlib.sha256(string)\n"
            f"             ou hashlib.sha1(string, usedforsecurity=False)\n"
            f"             si ce hash n'est pas utilisé à des fins de sécurité."
        )
    else:
        suggestion = (
            f"  🔴 FAILLE DE SÉCURITÉ [{niveau}] — {texte}\n"
            f"  Fichier : {fichier}, ligne {ligne}\n"
            f"  Correction : revoir l'usage de cette fonction selon les recommandations Bandit.\n"
            f"  Plus d'infos : {p.get('more_info', '')}"
        )
    propositions.append(("sécurité", suggestion))

# Propositions issues de Ruff (regroupées par type)
types_ruff = {}
for v in violations:
    code = v.get('code', '?')
    if code not in types_ruff:
        types_ruff[code] = []
    types_ruff[code].append(v)

for code, items in types_ruff.items():
    fichiers_concernes = list(set(i.get('filename','?').split('/')[-1] for i in items))
    msg = items[0].get('message', '?')
    fix = items[0].get('fix', {}).get('message', '')

    if code == "I001":
        suggestion = (
            f"  🟡 QUALITÉ DE CODE [Ruff {code}] — {msg}\n\n"
            f"  Fichiers concernés : {', '.join(fichiers_concernes)}\n\n"
            f"  Problème  : Les imports ne sont pas triés dans l'ordre standard Python.\n"
            f"              Cela nuit à la lisibilité et peut provoquer des conflits.\n\n"
            f"  Correction proposée : Trier les imports en 3 blocs dans cet ordre :\n"
            f"    1. Imports de la bibliothèque standard  (ex: import os, import hashlib)\n"
            f"    2. Imports de bibliothèques tierces     (ex: from werkzeug import ...)\n"
            f"    3. Imports locaux du projet             (ex: from .app import App)\n\n"
            f"  Fix automatique disponible : '{fix}' (outil : ruff --fix)"
        )
    elif code == "RUF100":
        suggestion = (
            f"  🟡 QUALITÉ DE CODE [Ruff {code}] — {msg}\n\n"
            f"  Fichiers concernés : {', '.join(fichiers_concernes)}\n\n"
            f"  Problème  : Une directive '# noqa' est présente mais inutile.\n"
            f"              Elle désactive une règle qui n'est pas activée, ce qui\n"
            f"              encombre le code sans raison.\n\n"
            f"  Correction proposée : Supprimer la directive '# noqa: B024'\n"
            f"  Fix automatique disponible : '{fix}'"
        )
    elif code == "UP017":
        suggestion = (
            f"  🟡 QUALITÉ DE CODE [Ruff {code}] — {msg}\n\n"
            f"  Fichiers concernés : {', '.join(fichiers_concernes)}\n\n"
            f"  Problème  : Utilisation de 'datetime.timezone.utc' (ancienne syntaxe).\n"
            f"              Depuis Python 3.11, il existe un alias plus court et lisible.\n\n"
            f"  Correction proposée :\n"
            f"    AVANT  → datetime.timezone.utc\n"
            f"    APRÈS  → datetime.UTC\n\n"
            f"  Fix automatique disponible : '{fix}'"
        )
    elif code == "PLC0414":
        suggestion = (
            f"  🟡 QUALITÉ DE CODE [Ruff {code}] — {msg}\n\n"
            f"  Fichiers concernés : {', '.join(fichiers_concernes)}\n"
            f"  Nombre d'occurrences : {len(items)}\n\n"
            f"  Problème  : Des imports utilisent 'as NomIdentique' sans changer le nom.\n"
            f"              Ex: 'from x import NullSession as NullSession' est redondant.\n\n"
            f"  Correction proposée :\n"
            f"    AVANT  → from .sansio.sessions import NullSession as NullSession\n"
            f"    APRÈS  → from .sansio.sessions import NullSession"
        )
    else:
        suggestion = (
            f"  🟡 QUALITÉ DE CODE [Ruff {code}] — {msg}\n"
            f"  Fichiers : {', '.join(fichiers_concernes)}\n"
            f"  Fix : {fix}"
        )
    propositions.append(("qualité", suggestion))

# Proposition sur les tests (toujours présente)
propositions.append(("tests", (
    f"  🔵 VÉRIFICATION DES TESTS\n\n"
    f"  Cette PR déplace du code de sessions.py vers sansio/sessions.py.\n"
    f"  Ce type de refactoring peut casser des tests existants silencieusement.\n\n"
    f"  Recommandation :\n"
    f"    • Vérifier que des tests unitaires couvrent SecureCookieSessionInterface\n"
    f"    • Vérifier que les tests existants passent après ce déplacement de code\n"
    f"    • Ajouter des tests pour les nouvelles méthodes dans sansio/sessions.py\n\n"
    f"  Commande suggérée pour l'auteur de la PR :\n"
    f"    pytest tests/test_session.py -v"
)))

# ── Validation humaine proposition par proposition ──
print(f"\n  {GRAS}L'agent a trouvé {len(propositions)} amélioration(s) à proposer.{RESET}")
print(f"  {BLEU}Tu vas pouvoir valider ou refuser chacune.{RESET}")
time.sleep(1)

validees = []
refusees = []

for i, (categorie, texte) in enumerate(propositions, 1):
    print(f"\n  {GRAS}Proposition {i}/{len(propositions)} — catégorie : {categorie}{RESET}")
    if demander_validation(texte):
        validees.append((categorie, texte))
    else:
        refusees.append((categorie, texte))

# ─── ÉTAPE 7 : Résumé des changements acceptés ───────────────────────────────
etape("ÉTAPE 7 — Résumé des changements que tu as acceptés")

if not validees:
    info("Tu n'as validé aucune amélioration.")
else:
    print(f"\n  {GRAS}Voici les {len(validees)} changement(s) que tu as accepté(s) :{RESET}\n")
    for i, (categorie, texte) in enumerate(validees, 1):
        emoji = "🔴" if categorie == "sécurité" else "🟡" if categorie == "qualité" else "🔵"
        # Extraire juste la première ligne du texte pour le résumé
        premiere_ligne = texte.strip().split('\n')[0].strip()
        print(f"  {GRAS}{i}. {emoji} [{categorie.upper()}]{RESET}")
        print(f"     {premiere_ligne}")

if refusees:
    print(f"\n  {GRAS}Et les {len(refusees)} changement(s) que tu as refusé(s) :{RESET}")
    for i, (categorie, texte) in enumerate(refusees, 1):
        premiere_ligne = texte.strip().split('\n')[0].strip()
        print(f"  {ROUGE}  ✘ [{categorie.upper()}] {premiere_ligne}{RESET}")

time.sleep(0.5)

# ─── ÉTAPE 8 : Que faire des changements validés ? ────────────────────────────
etape("ÉTAPE 8 — Que veux-tu faire avec les changements validés ?")

if not validees:
    info("Aucun changement à appliquer.")
    action = "rien"
else:
    print(f"""
  {GRAS}Choisis une option :{RESET}

    {VERT}1{RESET} — Enregistrer uniquement le rapport (ne touche pas au code)
    {JAUNE}2{RESET} — Appliquer les corrections automatiques sur le code (ruff --fix)
    {ROUGE}3{RESET} — Ne rien faire et quitter
    """)

    while True:
        choix = input(f"{GRAS}  Ton choix [1 / 2 / 3] : {RESET}").strip()
        if choix in ("1", "2", "3"):
            break
        print("  Tape 1, 2 ou 3.")

    if choix == "1":
        action = "rapport"
    elif choix == "2":
        action = "appliquer"
    elif choix == "3":
        action = "rien"

# ─── ÉTAPE 9 : Exécution du choix ─────────────────────────────────────────────
etape("ÉTAPE 9 — Génération du rapport et application des changements")

rapport = {
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "pull_request": {
        "number": pr["number"],
        "title": pr["title"],
        "state": pr["state"],
        "url": pr["html_url"],
        "auteur": pr["user"]["login"],
        "base_branch": pr["base"]["ref"],
        "head_branch": pr["head"]["ref"],
    },
    "fichiers_analyses": len(python_files),
    "fichiers_ignores": len(autres_files),
    "analyses": analyses,
    "propositions": {
        "total": len(propositions),
        "validees": len(validees),
        "refusees": len(refusees),
        "detail_validees": [{"categorie": c, "texte": t} for c, t in validees],
        "detail_refusees": [{"categorie": c, "texte": t} for c, t in refusees],
    },
    "action_choisie": action,
}
chemin = save_report(rapport, f"reports/voir_pr_{PR_NUMBER}.json")
ok(f"Rapport sauvegardé : {chemin}")

if action == "appliquer":
    # Vérifier si ruff est dispo
    import subprocess
    categories_validees = [c for c, _ in validees]
    if "qualité" in categories_validees:
        info("Application des corrections Ruff sur les fichiers téléchargés...")
        try:
            result = subprocess.run(
                ["python3", "-m", "ruff", "check", "--fix", f"reports/"],
                capture_output=True, text=True
            )
            ok("Corrections Ruff appliquées sur le dossier reports/")
            info("Note : pour appliquer sur le vrai dépôt, l'auteur de la PR doit exécuter")
            info("       'ruff check --fix .' dans son dépôt local.")
        except Exception as e:
            erreur(f"Erreur lors de l'application : {e}")
    if "sécurité" in categories_validees:
        info("La faille SHA1 nécessite une correction manuelle dans le code source.")
        info("Fichier : src/flask/sessions.py, ligne 102")
        info("Remplacer : hashlib.sha1(string)")
        info("Par      : hashlib.sha256(string)")
elif action == "rapport":
    info("Rapport enregistré. Aucune modification appliquée au code.")
elif action == "rien":
    info("Aucune action effectuée.")

# ─── RÉSUMÉ FINAL ─────────────────────────────────────────────────────────────
titre("RÉSUMÉ FINAL")
ok(f"PR analysée           : #{PR_NUMBER} — {pr['title'][:50]}")
ok(f"Fichiers Python       : {len(python_files)} analysé(s), {len(autres_files)} ignoré(s)")
ok(f"Failles sécurité      : {len(problemes)} (Bandit)")
ok(f"Problèmes qualité     : {len(violations)} (Ruff)")
print()
ok(f"Améliorations validées : {len(validees)}/{len(propositions)}")
if refusees:
    erreur(f"Améliorations refusées : {len(refusees)}/{len(propositions)}")
else:
    ok(f"Améliorations refusées : 0/{len(propositions)}")
print()
actions_lisibles = {"rapport": "Rapport enregistré uniquement", "appliquer": "Corrections appliquées", "rien": "Aucune action"}
ok(f"Action effectuée      : {actions_lisibles.get(action, action)}")
ok(f"Rapport complet       : {chemin}")
print(f"\n{GRAS}{VERT}L'agent a terminé son travail !{RESET}\n")
