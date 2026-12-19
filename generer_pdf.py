"""
Genere la documentation PDF de l'agent IA.
"""
from datetime import datetime

from fpdf import FPDF
from fpdf.enums import XPos, YPos


class PDF(FPDF):
    def header(self):
        self.set_fill_color(30, 30, 50)
        self.rect(0, 0, 210, 18, 'F')
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(255, 255, 255)
        self.set_xy(0, 5)
        self.cell(0, 8, "Agent IA - Revue automatique de Pull Requests GitHub", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)
        self.set_y(22)

    def footer(self):
        self.set_y(-13)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8,
                  f"Page {self.page_no()} | Documentation technique | {datetime.now().strftime('%d/%m/%Y')}",
                  align="C")

    def titre_section(self, texte):
        self.ln(4)
        self.set_fill_color(30, 30, 50)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 12)
        self.cell(0, 9, f"  {texte}", fill=True,
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def sous_titre(self, texte):
        self.ln(2)
        self.set_fill_color(220, 230, 245)
        self.set_text_color(20, 20, 80)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 7, f"   {texte}", fill=True,
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)
        self.ln(1)

    def texte(self, contenu, taille=9.5):
        self.set_font("Helvetica", "", taille)
        self.set_text_color(40, 40, 40)
        self.set_x(self.l_margin)
        self.multi_cell(self.w - self.l_margin - self.r_margin, 6, contenu)
        self.ln(1)

    def code(self, contenu):
        self.set_fill_color(240, 240, 240)
        self.set_draw_color(180, 180, 180)
        self.set_font("Courier", "", 8.5)
        self.set_text_color(20, 20, 100)
        self.set_x(self.l_margin)
        self.multi_cell(self.w - self.l_margin - self.r_margin, 5.5, contenu, border=1, fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def puce(self, texte):
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(40, 40, 40)
        self.set_x(self.l_margin)
        self.multi_cell(self.w - self.l_margin - self.r_margin, 6, f"    >>  {texte}")

    def tableau_ligne(self, col1, col2, col3, header=False):
        if header:
            self.set_fill_color(60, 90, 160)
            self.set_text_color(255, 255, 255)
            self.set_font("Helvetica", "B", 9)
        else:
            self.set_fill_color(245, 247, 252)
            self.set_text_color(30, 30, 30)
            self.set_font("Helvetica", "", 9)
        self.cell(55, 7, col1, border=1, fill=True)
        self.cell(85, 7, col2, border=1, fill=True)
        self.cell(50, 7, col3, border=1, fill=True)
        self.ln()
        self.set_text_color(0, 0, 0)


# ── Creation du PDF ──────────────────────────────────────────────────────────
pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.set_margins(15, 20, 15)

# ════════════════════════════════════════════════════════════════════════════
# PAGE DE COUVERTURE
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.set_fill_color(30, 30, 50)
pdf.rect(0, 0, 210, 297, 'F')

pdf.set_y(60)
pdf.set_font("Helvetica", "B", 28)
pdf.set_text_color(255, 255, 255)
pdf.cell(0, 14, "Agent IA", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font("Helvetica", "B", 20)
pdf.set_text_color(100, 160, 255)
pdf.cell(0, 10, "Revue automatique de Pull Requests", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.cell(0, 10, "GitHub", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.ln(10)
pdf.set_draw_color(100, 160, 255)
pdf.set_line_width(0.5)
pdf.line(40, pdf.get_y(), 170, pdf.get_y())
pdf.ln(10)

pdf.set_font("Helvetica", "", 13)
pdf.set_text_color(200, 210, 230)
pdf.cell(0, 8, "Documentation technique complete", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(5)
pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(150, 160, 180)
pdf.cell(0, 7, f"Generee le {datetime.now().strftime('%d/%m/%Y')}", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.set_y(220)
pdf.set_font("Helvetica", "B", 10)
pdf.set_text_color(100, 160, 255)
pdf.cell(0, 6, "CONTENU", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(3)
sections = [
    "1. Presentation du projet",
    "2. Architecture et structure des fichiers",
    "3. Fonctionnement etape par etape",
    "4. Les outils d'analyse : Bandit et Ruff",
    "5. Integration GitHub Actions",
    "6. Validation humaine des propositions",
    "7. Resultats obtenus sur Flask PR #5660",
    "8. Comment utiliser l'agent",
]
pdf.set_font("Helvetica", "", 10)
pdf.set_text_color(190, 200, 220)
for s in sections:
    pdf.cell(0, 7, s, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 1 — PRESENTATION
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("1. Presentation du projet")

pdf.texte(
    "Cet agent IA a ete concu pour automatiser la revue de Pull Requests sur GitHub. "
    "Son objectif est d'analyser le code soumis dans une PR, detecter les failles de securite, "
    "identifier les problemes de qualite, et proposer des corrections concretes a un developpeur humain "
    "qui decide ensuite d'accepter ou de refuser chaque suggestion."
)

pdf.sous_titre("Probleme resolu")
pdf.texte(
    "Reviser manuellement chaque Pull Request est chronophage et sujet aux erreurs humaines. "
    "Les failles de securite ou les mauvaises pratiques de code peuvent passer inapercues "
    "lors d'une revue manuelle, surtout dans les projets a fort volume de PR."
)

pdf.sous_titre("Solution apportee")
pdf.puce("Analyse automatique declenchee a chaque PR ouverte ou mise a jour")
pdf.puce("Detection des failles de securite avec Bandit (outil de reference Python)")
pdf.puce("Verification de la qualite du code avec Ruff (linter Python ultra-rapide)")
pdf.puce("Propositions de corrections claires avec exemples avant/apres")
pdf.puce("Validation humaine requise avant toute action - l'agent ne modifie rien seul")
pdf.puce("Commentaire automatique poste directement sur la PR GitHub")
pdf.puce("Rapport JSON complet sauvegarde comme artefact telechargeable")
pdf.ln(2)

pdf.sous_titre("Technologies utilisees")
pdf.tableau_ligne("Technologie", "Role", "Version", header=True)
pdf.tableau_ligne("Python", "Langage principal de l'agent", "3.11+")
pdf.tableau_ligne("Bandit", "Detection de failles de securite", "1.7.9+")
pdf.tableau_ligne("Ruff", "Linter et verification qualite", "0.6.0+")
pdf.tableau_ligne("GitHub API REST", "Acces aux PRs et publication", "v3")
pdf.tableau_ligne("GitHub Actions", "Automatisation CI/CD", "ubuntu-latest")
pdf.tableau_ligne("python-dotenv", "Gestion des variables d'env.", "1.0.0+")
pdf.tableau_ligne("OpenAI (optionnel)", "Synthese IA des resultats", "GPT-4.1-mini")

# ════════════════════════════════════════════════════════════════════════════
# SECTION 2 — ARCHITECTURE
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("2. Architecture et structure des fichiers")

pdf.texte("Le projet est organise comme suit :")

pdf.code(
    "agent_ia_revue_github/\n"
    "|\n"
    "+-- main.py                  Point d'entree principal (CLI)\n"
    "+-- voir_agent.py            Script interactif avec validation humaine\n"
    "+-- post_comment.py          Poste le rapport comme commentaire GitHub\n"
    "+-- generer_pdf.py           Genere cette documentation PDF\n"
    "+-- requirements.txt         Dependances Python du projet\n"
    "+-- .env                     Variables d'environnement (tokens, cles)\n"
    "+-- .env.example             Modele du fichier .env\n"
    "|\n"
    "+-- agent_review/            Package principal de l'agent\n"
    "|   +-- __init__.py\n"
    "|   +-- github_client.py     Communication avec l'API GitHub\n"
    "|   +-- reviewer.py          Orchestrateur principal de la revue\n"
    "|   +-- analyzers.py         Execution de Bandit et Ruff\n"
    "|   +-- ai_reviewer.py       Synthese IA via OpenAI (optionnel)\n"
    "|   +-- reporting.py         Sauvegarde du rapport JSON\n"
    "|\n"
    "+-- .github/\n"
    "|   +-- workflows/\n"
    "|       +-- review_pr.yml    Workflow GitHub Actions\n"
    "|\n"
    "+-- reports/                 Rapports JSON generes\n"
)

pdf.sous_titre("Role de chaque fichier cle")

pdf.set_font("Helvetica", "B", 9.5)
pdf.set_text_color(20, 20, 80)
pdf.multi_cell(0, 6, "github_client.py")
pdf.texte(
    "Gere toute la communication avec l'API REST GitHub. Se connecte avec le token, "
    "recupere les informations de la PR, liste les fichiers modifies, telecharge leur "
    "contenu encode en base64, et publie les commentaires."
)

pdf.set_font("Helvetica", "B", 9.5)
pdf.set_text_color(20, 20, 80)
pdf.multi_cell(0, 6, "reviewer.py")
pdf.texte(
    "Orchestrateur central. Coordonne toutes les etapes : recupere la PR, filtre les "
    "fichiers Python, les telecharge dans un dossier temporaire, lance les analyseurs, "
    "appelle l'IA si disponible, et assemble le rapport final."
)

pdf.set_font("Helvetica", "B", 9.5)
pdf.set_text_color(20, 20, 80)
pdf.multi_cell(0, 6, "analyzers.py")
pdf.texte(
    "Lance Bandit et Ruff en sous-processus sur les fichiers telecharges. "
    "Capture leurs sorties JSON, gere les timeouts et les erreurs, et retourne "
    "les resultats structures."
)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 3 — FONCTIONNEMENT ETAPE PAR ETAPE
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("3. Fonctionnement etape par etape")

etapes = [
    ("Etape 1 - Connexion a GitHub",
     "L'agent lit le token GITHUB_TOKEN depuis le fichier .env et initialise "
     "une session HTTP avec les en-tetes requis par l'API GitHub v3. "
     "Le token doit avoir les permissions 'repo' (lecture) et 'pull-requests: write'."),

    ("Etape 2 - Recuperation de la Pull Request",
     "L'agent appelle GET /repos/{owner}/{repo}/pulls/{number} pour recuperer "
     "toutes les metadonnees de la PR : titre, etat, branche source et cible, "
     "auteur, SHA du commit de tete."),

    ("Etape 3 - Liste des fichiers modifies",
     "L'agent appelle GET /repos/{owner}/{repo}/pulls/{number}/files. "
     "GitHub pagine les resultats par 100. L'agent parcourt toutes les pages "
     "pour recuperer la liste complete des fichiers avec leurs statistiques "
     "(ajouts, suppressions, statut)."),

    ("Etape 4 - Filtrage des fichiers Python",
     "Seuls les fichiers avec l'extension .py sont retenus. Les fichiers "
     "TypeScript, JavaScript, YAML, etc. sont ignores car Bandit et Ruff "
     "sont des outils specifiques a Python. Les chemins sont valides pour "
     "eviter les path traversal (pas de '..' ni de chemin absolu)."),

    ("Etape 5 - Telechargement dans un dossier temporaire",
     "Chaque fichier Python est telecharge via GET /repos/{owner}/{repo}/contents/{path}"
     "?ref={sha}. GitHub retourne le contenu encode en base64. L'agent le decode "
     "et le sauvegarde dans un dossier temporaire cree avec tempfile.TemporaryDirectory()."),

    ("Etape 6 - Analyse statique avec Bandit et Ruff",
     "Bandit est lance avec 'python -m bandit -r . -f json' sur le dossier temporaire. "
     "Ruff est lance avec 'python -m ruff check . --output-format json'. "
     "Les deux s'executent en sous-processus Python avec un timeout de 90 secondes. "
     "Leurs sorties JSON sont parsees et structurees."),

    ("Etape 7 - Synthese IA (optionnel)",
     "Si OPENAI_API_KEY est defini, l'agent envoie a GPT-4.1-mini un resume "
     "de la PR (titre, description, fichiers, resultats Bandit/Ruff) et demande "
     "une synthese avec recommandations. Sans cle, cette etape est ignoree."),

    ("Etape 8 - Validation humaine",
     "L'agent presente chaque probleme detecte avec une explication claire et "
     "une correction concrete (avant/apres). L'humain repond 'o' ou 'n' pour "
     "chaque proposition. Aucune modification n'est appliquee sans accord."),

    ("Etape 9 - Rapport et commentaire GitHub",
     "Un rapport JSON complet est sauvegarde dans reports/pr_{number}.json. "
     "Le script post_comment.py construit un commentaire Markdown formate "
     "et le publie via POST /repos/{owner}/{repo}/issues/{number}/comments."),
]

for titre_e, desc in etapes:
    pdf.sous_titre(titre_e)
    pdf.texte(desc)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 4 — BANDIT ET RUFF
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("4. Les outils d'analyse : Bandit et Ruff")

pdf.sous_titre("Bandit - Detection de failles de securite")
pdf.texte(
    "Bandit est l'outil de reference pour l'analyse de securite statique du code Python. "
    "Il inspecte l'AST (arbre syntaxique abstrait) du code et detecte les patterns "
    "dangereux selon une bibliotheque de regles (plugins)."
)
pdf.puce("B324 - Utilisation de hachages faibles (SHA1, MD5) pour la securite")
pdf.puce("B501 - Desactivation de la verification SSL")
pdf.puce("B102 - Utilisation de exec() avec du contenu non filtre")
pdf.puce("B106 - Mots de passe hardcodes dans le code source")
pdf.puce("B301 - Deserialisation avec pickle (risque d'execution de code)")
pdf.ln(2)
pdf.texte("Exemple de sortie Bandit pour la PR Flask #5660 :")
pdf.code(
    '{\n'
    '  "filename": "./src/flask/sessions.py",\n'
    '  "issue_severity": "HIGH",\n'
    '  "issue_confidence": "HIGH",\n'
    '  "issue_text": "Use of weak SHA1 hash for security.",\n'
    '  "line_number": 102,\n'
    '  "issue_cwe": {"id": 327},\n'
    '  "more_info": "https://bandit.readthedocs.io/..."\n'
    '}'
)

pdf.sous_titre("Ruff - Qualite et style du code")
pdf.texte(
    "Ruff est un linter Python ecrit en Rust, 10 a 100x plus rapide que Flake8. "
    "Il implemente des centaines de regles issues de Flake8, isort, pyupgrade, etc. "
    "Il peut aussi corriger automatiquement certains problemes avec --fix."
)
pdf.tableau_ligne("Code Ruff", "Regle", "Description", header=True)
pdf.tableau_ligne("I001", "isort", "Imports non tries ou mal formates")
pdf.tableau_ligne("RUF100", "Ruff natif", "Directive noqa inutile")
pdf.tableau_ligne("UP017", "pyupgrade", "Utiliser datetime.UTC plutot que timezone.utc")
pdf.tableau_ligne("PLC0414", "Pylint", "Alias d'import identique au nom original")
pdf.tableau_ligne("E501", "pycodestyle", "Ligne trop longue (> 79 caracteres)")
pdf.tableau_ligne("F401", "Pyflakes", "Import non utilise")

# ════════════════════════════════════════════════════════════════════════════
# SECTION 5 — GITHUB ACTIONS
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("5. Integration GitHub Actions")

pdf.texte(
    "GitHub Actions est la plateforme CI/CD integree a GitHub. "
    "Le fichier .github/workflows/review_pr.yml definit un workflow qui se declenche "
    "automatiquement a chaque evenement sur une Pull Request."
)

pdf.sous_titre("Declenchement automatique")
pdf.texte("Le workflow se lance dans trois cas :")
pdf.puce("opened - quand une nouvelle PR est ouverte")
pdf.puce("synchronize - quand un nouveau commit est pousse sur la PR")
pdf.puce("reopened - quand une PR fermee est reuverte")
pdf.ln(2)

pdf.sous_titre("Les 6 etapes du workflow")
pdf.tableau_ligne("Etape", "Description", "Outil", header=True)
pdf.tableau_ligne("1. Checkout", "Recupere le code du depot", "actions/checkout@v4")
pdf.tableau_ligne("2. Python", "Installe Python 3.11 + cache pip", "actions/setup-python@v5")
pdf.tableau_ligne("3. Dependances", "pip install -r requirements.txt", "pip")
pdf.tableau_ligne("4. Agent IA", "python3 main.py --pr $PR_NUMBER", "Python")
pdf.tableau_ligne("5. Commentaire", "post_comment.py -> PR GitHub", "Python + API GitHub")
pdf.tableau_ligne("6. Artefact", "Sauvegarde rapport JSON 30 jours", "actions/upload-artifact@v4")
pdf.ln(2)

pdf.sous_titre("Configuration des secrets GitHub")
pdf.texte(
    "Les tokens et cles API ne doivent jamais etre dans le code. "
    "Ils sont configures dans : Settings -> Secrets and variables -> Actions"
)
pdf.tableau_ligne("Secret", "Valeur", "Obligatoire ?", header=True)
pdf.tableau_ligne("GITHUB_TOKEN", "Fourni automatiquement par GitHub", "Oui (auto)")
pdf.tableau_ligne("OPENAI_API_KEY", "Cle API OpenAI (sk-...)", "Non (optionnel)")
pdf.ln(2)

pdf.sous_titre("Extrait du fichier review_pr.yml")
pdf.code(
    "on:\n"
    "  pull_request:\n"
    "    types: [opened, synchronize, reopened]\n"
    "\n"
    "jobs:\n"
    "  review:\n"
    "    runs-on: ubuntu-latest\n"
    "    steps:\n"
    "      - uses: actions/checkout@v4\n"
    "      - uses: actions/setup-python@v5\n"
    "        with:\n"
    "          python-version: '3.11'\n"
    "      - run: pip install -r requirements.txt\n"
    "      - run: python3 main.py --pr ${{ github.event.pull_request.number }}\n"
    "        env:\n"
    "          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}\n"
    "      - run: python3 post_comment.py\n"
)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 6 — VALIDATION HUMAINE
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("6. Validation humaine des propositions")

pdf.texte(
    "Un principe fondamental de cet agent est que l'humain garde le controle total. "
    "L'agent analyse et propose, mais ne modifie jamais le code sans accord explicite. "
    "Ce principe s'appelle 'Human-in-the-loop'."
)

pdf.sous_titre("Deroulement de la validation interactive")
pdf.texte("Le script voir_agent.py presente chaque proposition une a une :")
pdf.code(
    "------------------------------------------------------------\n"
    "  PROPOSITION DE L'AGENT\n"
    "------------------------------------------------------------\n"
    "  FAILLE DE SECURITE [HIGH] - Use of weak SHA1 hash\n"
    "\n"
    "  Fichier : sessions.py, ligne 102\n"
    "\n"
    "  Probleme  : SHA1 est un algorithme cryptographiquement faible.\n"
    "\n"
    "  Correction proposee :\n"
    "    AVANT  -> hashlib.sha1(string)\n"
    "    APRES  -> hashlib.sha256(string)\n"
    "------------------------------------------------------------\n"
    "  Valider cette amelioration ? [o = oui / n = non] : _"
)

pdf.sous_titre("Les 3 actions disponibles apres validation")
pdf.puce("Option 1 - Enregistrer le rapport : sauvegarde le JSON sans toucher au code")
pdf.puce("Option 2 - Appliquer les corrections : execute ruff --fix automatiquement")
pdf.puce("Option 3 - Ne rien faire : quitte sans action")
pdf.ln(2)

pdf.sous_titre("Ce que contient le rapport final")
pdf.texte(
    "Le rapport JSON sauvegarde dans reports/ contient toutes les informations "
    "de la revue : metadonnees de la PR, fichiers analyses, resultats bruts de "
    "Bandit et Ruff, propositions validees et refusees par l'humain, et l'action finale choisie."
)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 7 — RESULTATS OBTENUS
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("7. Resultats obtenus sur Flask PR #5660")

pdf.texte(
    "Le test concret a ete effectue sur la Pull Request #5660 du depot pallets/flask "
    "(framework web Python). Cette PR deplace du code de sessions.py vers un nouveau "
    "fichier sansio/sessions.py dans le cadre d'une refactorisation."
)

pdf.sous_titre("Informations de la PR")
pdf.tableau_ligne("Champ", "Valeur", "", header=True)
pdf.tableau_ligne("Numero", "#5660", "")
pdf.tableau_ligne("Titre", "Move parts of the session code to sansio", "")
pdf.tableau_ligne("Auteur", "pgjones", "")
pdf.tableau_ligne("Branche", "session -> main", "")
pdf.tableau_ligne("Fichiers modifies", "2 fichiers Python", "")
pdf.tableau_ligne("Lignes ajoutees", "+215 (sansio/sessions.py)", "")
pdf.tableau_ligne("Lignes supprimees", "-203 (sessions.py)", "")
pdf.ln(2)

pdf.sous_titre("Failles detectees par Bandit")
pdf.tableau_ligne("Fichier", "Probleme", "Severite", header=True)
pdf.tableau_ligne("sessions.py:102", "SHA1 faible (CWE-327)", "HIGH")
pdf.ln(2)
pdf.texte(
    "Explication : La fonction utilise hashlib.sha1() pour generer un hash de session. "
    "SHA1 est considere cryptographiquement casse depuis 2017. "
    "La correction est de remplacer par hashlib.sha256() ou d'ajouter usedforsecurity=False "
    "si ce hash n'est pas utilise a des fins de securite."
)

pdf.sous_titre("Problemes detectes par Ruff")
pdf.tableau_ligne("Code", "Fichier(s)", "Occurrences", header=True)
pdf.tableau_ligne("I001", "sessions.py + sansio/sessions.py", "3")
pdf.tableau_ligne("RUF100", "sansio/sessions.py", "1")
pdf.tableau_ligne("UP017", "sansio/sessions.py", "1")
pdf.tableau_ligne("PLC0414", "sessions.py", "3")
pdf.ln(2)

pdf.sous_titre("Conclusion de l'analyse")
pdf.texte(
    "Sur 296 lignes de code Python analysees (2 fichiers), l'agent a detecte "
    "1 faille de securite de niveau HIGH et 8 problemes de qualite de code. "
    "Certaines corrections sont automatisables (ruff --fix), d'autres necessitent "
    "une intervention manuelle du developpeur (remplacement de SHA1)."
)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 8 — COMMENT UTILISER
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("8. Comment utiliser l'agent")

pdf.sous_titre("Prerequis")
pdf.puce("Python 3.11 ou superieur installe sur la machine")
pdf.puce("Un token GitHub avec acces en lecture aux Pull Requests")
pdf.puce("Un depot GitHub public ou prive avec des PRs Python ouvertes")
pdf.puce("(Optionnel) Une cle API OpenAI pour la synthese IA")
pdf.ln(2)

pdf.sous_titre("Installation locale")
pdf.code(
    "# 1. Aller dans le dossier du projet\n"
    "cd ~/Desktop/agent_ia_revue_github\n"
    "\n"
    "# 2. Installer les dependances\n"
    "pip3 install -r requirements.txt\n"
    "\n"
    "# 3. Creer le fichier .env\n"
    "cp .env.example .env\n"
    "nano .env   # puis remplir avec vos tokens"
)

pdf.sous_titre("Contenu du fichier .env")
pdf.code(
    "GITHUB_TOKEN=ghp_votre_token_ici\n"
    "GITHUB_REPOSITORY=proprietaire/nom-du-depot\n"
    "OPENAI_API_KEY=sk-...  # optionnel\n"
    "OPENAI_MODEL=gpt-4.1-mini"
)

pdf.sous_titre("Lancer l'agent")
pdf.code(
    "# Mode simple (rapport JSON uniquement)\n"
    "python3 main.py --pr 5660\n"
    "\n"
    "# Mode interactif (voir l'agent + validation humaine)\n"
    "python3 voir_agent.py\n"
    "\n"
    "# Changer le numero de PR\n"
    "sed -i '' 's/PR_NUMBER = .*/PR_NUMBER = 1234/' voir_agent.py"
)

pdf.sous_titre("Integration GitHub Actions (automatique)")
pdf.texte(
    "Une fois le fichier .github/workflows/review_pr.yml present dans le depot, "
    "l'agent se declenche automatiquement a chaque PR. "
    "Le workflow est visible dans l'onglet 'Actions' du depot GitHub."
)
pdf.code(
    "# Pousser le workflow sur GitHub\n"
    "git add .github/workflows/review_pr.yml\n"
    "git add post_comment.py\n"
    "git commit -m 'feat: ajout de l agent IA de revue PR'\n"
    "git push origin main\n"
    "\n"
    "# Configurer le secret OpenAI (optionnel) :\n"
    "# Settings -> Secrets -> Actions -> New repository secret\n"
    "# Nom : OPENAI_API_KEY   Valeur : sk-..."
)

pdf.sous_titre("Resultat attendu apres chaque PR")
pdf.texte(
    "Un commentaire apparait automatiquement sur la PR GitHub avec :\n"
    "- Le bilan des failles de securite (Bandit)\n"
    "- Les problemes de qualite de code (Ruff) avec tableau\n"
    "- Les corrections suggerees avec exemples de code\n"
    "- La recommandation de verifier les tests\n"
    "- La synthese IA si OpenAI est configure\n"
    "- Un artefact telechargeable contenant le rapport JSON complet"
)

# ── Sauvegarde ───────────────────────────────────────────────────────────────
chemin_pdf = "/Users/kadidiatoutraore/Desktop/agent_ia_revue_github/documentation_agent_ia.pdf"
pdf.output(chemin_pdf)
print(f"PDF genere : {chemin_pdf}")
