"""
Genere le guide de demonstration PDF pour l'expose.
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
        self.cell(0, 8, "Agent IA de Revue de Code - Guide de Demonstration", align="C",
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)
        self.set_y(22)

    def footer(self):
        self.set_y(-13)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8,
                  f"Page {self.page_no()} | Guide de demonstration | {datetime.now().strftime('%d/%m/%Y')}",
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

pdf.set_y(55)
pdf.set_font("Helvetica", "B", 28)
pdf.set_text_color(255, 255, 255)
pdf.cell(0, 14, "Agent IA de Revue de Code", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.set_font("Helvetica", "B", 20)
pdf.set_text_color(100, 160, 255)
pdf.cell(0, 10, "Guide de Demonstration", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.ln(4)
pdf.set_font("Helvetica", "", 13)
pdf.set_text_color(200, 210, 230)
pdf.cell(0, 8, "Guide etape par etape pour l'expose", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.ln(6)
pdf.set_draw_color(100, 160, 255)
pdf.set_line_width(0.5)
pdf.line(40, pdf.get_y(), 170, pdf.get_y())
pdf.ln(8)

pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(150, 160, 180)
pdf.cell(0, 7, f"Genere le {datetime.now().strftime('%d/%m/%Y')}", align="C",
         new_x=XPos.LMARGIN, new_y=YPos.NEXT)

pdf.set_y(195)
pdf.set_font("Helvetica", "B", 10)
pdf.set_text_color(100, 160, 255)
pdf.cell(0, 6, "TABLE DES MATIERES", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.ln(4)

sections_toc = [
    "1. Comment fonctionne l'agent IA",
    "2. Les 2 erreurs detectees et leurs corrections",
    "3. DEMO 1 - Approuver et appliquer les corrections",
    "4. DEMO 2 - Rejeter et enregistrer le rapport",
    "5. Ce que montre cette demo : le principe Human-in-the-loop",
]
pdf.set_font("Helvetica", "", 10)
pdf.set_text_color(190, 200, 220)
for s in sections_toc:
    pdf.cell(0, 7, s, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 1 — COMMENT FONCTIONNE L'AGENT IA
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("1. Comment fonctionne l'agent IA")

pdf.texte(
    "Voici le schema complet du fonctionnement de l'agent, de la creation du code "
    "jusqu'au rapport final."
)

pdf.code(
    "[1] Developpeur pousse du code avec erreurs sur une branche\n"
    "         |\n"
    "         v\n"
    "[2] Developpeur cree une Pull Request sur GitHub\n"
    "         |\n"
    "         v\n"
    "[3] GitHub Actions declenche l'agent IA automatiquement\n"
    "         |\n"
    "         v\n"
    "[4] L'agent analyse le code\n"
    "     Bandit  -->  detecte les failles de securite\n"
    "     Ruff    -->  detecte les problemes de qualite\n"
    "         |\n"
    "         v\n"
    "[5] L'agent poste des commentaires sur la PR\n"
    "    Chaque commentaire = 1 erreur + correction proposee\n"
    "    + boutons : [OK Approuver] [KO Rejeter]\n"
    "         |\n"
    "         v\n"
    "[6] L'humain clique sur un bouton\n"
    "    GitHub ouvre un formulaire --> Submit --> agent enregistre\n"
    "         |\n"
    "         v\n"
    "[7] L'agent poste le rapport final sur la PR\n"
    "[8] Rapport JSON telechargeable depuis GitHub Actions > Artifacts\n"
    "[9] python3 lire_rapport.py reports/pr_X.json --> rapport HTML"
)

pdf.texte(
    "Voici ce que fait chaque etape en detail :"
)

pdf.puce(
    "Etape 1 : Le developpeur cree ou modifie un fichier Python contenant des "
    "erreurs (volontaires ou non) et pousse ses modifications sur une branche GitHub."
)
pdf.puce(
    "Etape 2 : Le developpeur ouvre une Pull Request pour demander la fusion de sa "
    "branche dans la branche principale (main). C'est cet evenement qui declenche tout."
)
pdf.puce(
    "Etape 3 : GitHub Actions detecte automatiquement l'ouverture de la PR grace au "
    "fichier de workflow .github/workflows/review_pr.yml et demarre l'agent IA."
)
pdf.puce(
    "Etape 4 : L'agent telecharge les fichiers Python de la PR, les analyse avec "
    "Bandit (securite) et Ruff (qualite), et structure les resultats."
)
pdf.puce(
    "Etape 5 : Pour chaque erreur trouvee, l'agent poste un commentaire sur la PR "
    "avec l'explication du probleme, la correction proposee, et deux liens cliquables "
    "(Approuver ou Rejeter)."
)
pdf.puce(
    "Etape 6 : L'humain lit les commentaires et clique sur Approuver ou Rejeter. "
    "GitHub ouvre un formulaire pre-rempli. L'humain soumet le formulaire. "
    "L'agent enregistre la decision."
)
pdf.puce(
    "Etapes 7-9 : L'agent compile toutes les decisions dans un rapport final, "
    "le poste sur la PR, et le sauvegarde en JSON. Ce rapport peut etre converti "
    "en HTML lisible avec python3 lire_rapport.py."
)

pdf.ln(2)
pdf.texte(
    "IMPORTANT : L'agent ne modifie PAS le code automatiquement. "
    "C'est le principe Human-in-the-loop : l'agent detecte et propose, "
    "l'humain valide et applique. Le developpeur garde le controle total sur "
    "toutes les modifications apportees a son code."
)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 2 — LES 2 ERREURS DETECTEES
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("2. Les 2 erreurs detectees et leurs corrections")

pdf.texte(
    "Le fichier test_securite.py contient 2 erreurs volontaires pour la demonstration. "
    "Voici le recapitulatif :"
)

pdf.tableau_ligne("Erreur", "Description", "Correction", header=True)
pdf.tableau_ligne(
    "Bandit B608 (Injection SQL)",
    "test_securite.py ligne 13 - requete SQL par concatenation. Risque CWE-89, Severite MEDIUM.",
    "Remplacer la chaine par un parametre ? et passer la valeur separement."
)
pdf.tableau_ligne(
    "Ruff F821 (Variable non definie)",
    "test_securite.py ligne 21 - taux_remise utilisee sans avoir ete definie.",
    "Ajouter taux_remise = 0.1 avant la ligne qui l'utilise."
)
pdf.ln(3)

pdf.sous_titre("Correction 1 - Injection SQL (Bandit B608)")
pdf.texte(
    "Une injection SQL est une attaque ou un utilisateur malveillant insere du code SQL "
    "dans un champ de saisie pour manipuler la base de donnees. Par exemple, entrer "
    "' OR 1=1 -- dans un champ nom peut donner acces a tous les utilisateurs."
)
pdf.code(
    "# AVANT (vulnerable - injection SQL possible)\n"
    "requete = \"SELECT * FROM utilisateurs WHERE nom = '\" + nom + \"'\"\n"
    "curseur.execute(requete)\n"
    "\n"
    "# APRES (securise - parametre prepare)\n"
    "requete = \"SELECT * FROM utilisateurs WHERE nom = ?\"\n"
    "curseur.execute(requete, (nom,))"
)
pdf.texte(
    "En utilisant un parametre ?, la valeur nom n'est jamais interpretee comme du SQL. "
    "Meme si un utilisateur entre ' OR 1=1 --, la requete reste sure car la valeur "
    "est traitee comme une donnee, pas comme du code SQL."
)

pdf.sous_titre("Correction 2 - Variable non definie (Ruff F821)")
pdf.texte(
    "Python leve une NameError a l'execution si une variable est utilisee sans etre "
    "definie. Ruff detecte ce probleme statiquement, avant meme d'executer le code, "
    "ce qui evite une erreur en production."
)
pdf.code(
    "# AVANT (erreur - taux_remise n'existe pas)\n"
    "def calculer_remise(prix):\n"
    "    return prix - (prix * taux_remise)\n"
    "\n"
    "# APRES (correct - variable definie)\n"
    "def calculer_remise(prix):\n"
    "    taux_remise = 0.1\n"
    "    return prix - (prix * taux_remise)"
)
pdf.texte(
    "Ruff detecte que taux_remise est utilisee a la ligne 21 mais n'a jamais ete definie "
    "nulle part dans la fonction ni en variable globale. La correction est simple : "
    "ajouter taux_remise = 0.1 au debut de la fonction."
)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 3 — DEMO 1
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("3. DEMO 1 - Approuver et appliquer les corrections")

pdf.sous_titre("Objectif : montrer que l'agent detecte les erreurs et que l'humain peut les corriger")

pdf.texte(
    "Dans cette premiere demonstration, on va passer par tout le cycle complet : "
    "pousser du code avec erreurs, laisser l'agent analyser, approuver les corrections, "
    "les appliquer manuellement, et verifier que l'agent confirme que tout est corrige."
)

pdf.sous_titre("Etape 1 - Creer la branche et pousser le fichier de test")
pdf.texte(
    "On cree une nouvelle branche de demonstration a partir de main, on ajoute le fichier "
    "de test qui contient les 2 erreurs volontaires, puis on envoie tout sur GitHub."
)
pdf.code(
    "cd /Users/kadidiatoutraore/Desktop/agent_ia_revue_github\n"
    "git checkout main\n"
    "git pull origin main\n"
    "git checkout -b demo/test-securite-final\n"
    "git add test_securite.py\n"
    "git commit -m \"demo: fichier avec erreurs volontaires pour tester l'agent IA\"\n"
    "git push origin demo/test-securite-final"
)
pdf.puce("git checkout main : revient sur la branche principale stable")
pdf.puce("git pull origin main : recupere les dernieres modifications depuis GitHub")
pdf.puce("git checkout -b demo/test-securite-final : cree une nouvelle branche locale")
pdf.puce("git add test_securite.py : prepare le fichier de test pour le commit")
pdf.puce("git commit -m \"...\" : enregistre le fichier dans l'historique git")
pdf.puce("git push origin demo/test-securite-final : envoie la branche sur GitHub")

pdf.sous_titre("Etape 2 - Creer la Pull Request sur GitHub")
pdf.texte(
    "Une Pull Request (PR) est une demande de fusion de code. En la creant, on declenche "
    "automatiquement l'agent IA via GitHub Actions. C'est l'evenement central de tout le systeme."
)
pdf.puce("Aller sur https://github.com/idakiitesha-code/agent-ia-revue-github")
pdf.puce("Cliquer sur l'onglet 'Pull requests' puis 'New pull request'")
pdf.puce("Base : main, Compare : demo/test-securite-final")
pdf.puce("Titre : Demo expose - Agent IA revue de code securite")
pdf.puce("Cliquer 'Create pull request'")
pdf.texte(
    "Pourquoi : GitHub Actions se declenche automatiquement des qu'une PR est creee "
    "sur ce depot. Le fichier .github/workflows/review_pr.yml definit ce comportement."
)

pdf.sous_titre("Etape 3 - Verifier que l'agent a tourne")
pdf.puce("Aller dans l'onglet 'Actions' du depot - verifier qu'un workflow vert est apparu")
pdf.puce("Retourner dans l'onglet 'Pull requests' - ouvrir la PR - voir les commentaires de l'agent")
pdf.puce("L'agent a poste 2 commentaires : un pour l'injection SQL, un pour la variable non definie")
pdf.puce("Chaque commentaire contient un lien cliquable avec les boutons Approuver/Rejeter")

pdf.sous_titre("Etape 4 - Approuver les corrections")
pdf.puce("Cliquer sur le lien 'Approuver' dans le premier commentaire de l'agent")
pdf.puce("GitHub ouvre un formulaire pre-rempli (c'est une nouvelle issue)")
pdf.puce("Cliquer 'Submit new issue' sans rien modifier")
pdf.puce("Repeter pour le deuxieme commentaire")
pdf.puce("Retourner sur la PR - l'agent confirme automatiquement les approbations")

pdf.sous_titre("Etape 5 - Appliquer les corrections manuellement")
pdf.texte(
    "L'agent a signale les erreurs et l'humain a approuve les corrections. Maintenant, "
    "l'humain applique les corrections dans le code. C'est le principe Human-in-the-loop : "
    "l'agent propose, l'humain decide et agit."
)
pdf.puce(
    "Correction 1 : remplacer la concatenation SQL par un parametre ? dans test_securite.py"
)
pdf.puce(
    "Correction 2 : ajouter taux_remise = 0.1 avant la ligne qui l'utilise"
)
pdf.code(
    "git add test_securite.py\n"
    "git commit -m \"fix: corrections approuvees par l'agent IA\"\n"
    "git push origin demo/test-securite-final"
)
pdf.puce("git add test_securite.py : prepare le fichier corrige")
pdf.puce("git commit -m \"fix: ...\" : enregistre les corrections dans l'historique")
pdf.puce("git push : envoie les corrections sur GitHub - l'agent re-analyse automatiquement")

pdf.sous_titre("Etape 6 - Verifier le resultat final")
pdf.puce("Attendre que GitHub Actions re-tourne (onglet Actions)")
pdf.puce("Sur la PR, l'agent poste un nouveau commentaire : Aucune erreur detectee")
pdf.puce("Telecharger le rapport JSON depuis Actions > Artifacts")
pdf.puce("Deplacer le fichier dans le dossier reports/")
pdf.code(
    "mv ~/Downloads/pr_X.json /Users/kadidiatoutraore/Desktop/agent_ia_revue_github/reports/\n"
    "python3 lire_rapport.py reports/pr_X.json\n"
    "open reports/pr_X.html"
)
pdf.puce("mv ~/Downloads/pr_X.json reports/ : deplace le rapport telecharge (remplacer X par le numero de PR)")
pdf.puce("python3 lire_rapport.py reports/pr_X.json : genere un rapport HTML lisible")
pdf.puce("open reports/pr_X.html : ouvre le rapport dans le navigateur")

# ════════════════════════════════════════════════════════════════════════════
# SECTION 4 — DEMO 2
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("4. DEMO 2 - Rejeter et enregistrer le rapport")

pdf.sous_titre(
    "Objectif : montrer que l'humain peut aussi rejeter les propositions, "
    "et que le rapport garde une trace"
)

pdf.texte(
    "Dans cette deuxieme demonstration, on va passer par le meme processus mais "
    "cette fois en rejetant les propositions de l'agent. Cela montre que l'humain "
    "garde le controle et que le rapport enregistre toutes les decisions."
)

pdf.sous_titre("Etape 1 - Creer une nouvelle branche depuis main")
pdf.texte(
    "Pour cette deuxieme demo, on cree une nouvelle branche propre depuis main "
    "pour recommencer avec les memes erreurs."
)
pdf.code(
    "cd /Users/kadidiatoutraore/Desktop/agent_ia_revue_github\n"
    "git checkout main\n"
    "git pull origin main\n"
    "git checkout -b demo/test-securite-demo2\n"
    "git add test_securite.py\n"
    "git commit -m \"demo2: erreurs volontaires pour demonstration rejet\"\n"
    "git push origin demo/test-securite-demo2"
)
pdf.puce("git checkout main : revient sur la branche principale")
pdf.puce("git pull origin main : met a jour la branche locale")
pdf.puce("git checkout -b demo/test-securite-demo2 : cree une 2eme branche de demo")
pdf.puce("Les commandes add/commit/push : memes que Demo 1, envoient le fichier sur GitHub")

pdf.sous_titre("Etape 2 - Creer la PR et attendre l'analyse")
pdf.puce("Aller sur https://github.com/idakiitesha-code/agent-ia-revue-github")
pdf.puce("Pull requests > New pull request")
pdf.puce("Base : main, Compare : demo/test-securite-demo2")
pdf.puce("Titre : Demo 2 - Test rejet des propositions")
pdf.puce("Creer la PR et attendre les commentaires de l'agent (onglet Actions)")

pdf.sous_titre("Etape 3 - Rejeter les corrections")
pdf.puce("Cliquer sur 'Rejeter' dans le premier commentaire de l'agent")
pdf.puce("GitHub ouvre un formulaire - cliquer 'Submit new issue'")
pdf.puce("Repeter pour le deuxieme commentaire")
pdf.puce("L'agent enregistre les rejets dans le rapport")
pdf.texte(
    "Rejeter signifie que l'humain a examine la proposition mais choisit de ne pas "
    "l'appliquer pour l'instant. Le rapport garde une trace de cette decision. "
    "Le code n'est pas modifie - c'est exactement ce qui est attendu."
)

pdf.sous_titre("Etape 4 - Telecharger et lire le rapport")
pdf.puce("Aller dans Actions > dernier workflow > section Artifacts")
pdf.puce("Telecharger le fichier rapport JSON")
pdf.puce("Le renommer en pr_X.json (X = numero de la PR)")
pdf.code(
    "mv ~/Downloads/pr_X.json /Users/kadidiatoutraore/Desktop/agent_ia_revue_github/reports/\n"
    "python3 lire_rapport.py reports/pr_X.json\n"
    "open reports/pr_X.html"
)
pdf.puce("Ces commandes sont identiques a la Demo 1, le processus est toujours le meme")
pdf.puce("Le rapport HTML montrera les erreurs avec le statut 'Rejete' pour chaque proposition")
pdf.puce("Le rapport montre l'historique complet : ce qui a ete trouve, propose, et la decision humaine")

pdf.sous_titre("Etape 5 - Montrer le rapport au professeur")
pdf.puce("Le navigateur s'ouvre avec le rapport HTML")
pdf.puce("On voit les 2 erreurs detectees avec statut 'Rejete'")
pdf.puce("On voit les corrections proposees par l'agent")
pdf.puce("On voit que le code n'a PAS ete modifie (c'est le comportement attendu)")

# ════════════════════════════════════════════════════════════════════════════
# SECTION 5 — HUMAN-IN-THE-LOOP
# ════════════════════════════════════════════════════════════════════════════
pdf.add_page()
pdf.titre_section("5. Ce que montre cette demo : le principe Human-in-the-loop")

pdf.texte(
    "Cette demonstration illustre un concept fondamental en intelligence artificielle "
    "appliquee : le Human-in-the-loop (litteralement : l'humain dans la boucle)."
)

pdf.texte(
    "L'agent IA ne prend aucune decision definitive seul. Il analyse, detecte, et propose "
    "- mais c'est toujours l'humain qui decide. Cette approche est essentielle pour garantir "
    "que les modifications de code sont voulues et comprises par les developpeurs."
)

pdf.sous_titre("Recapitulatif : Qui fait quoi ?")
pdf.tableau_ligne("Qui fait quoi", "L'agent IA", "L'humain (developpeur)", header=True)
pdf.tableau_ligne("Analyse le code", "Automatique", "Manuel (trop long)")
pdf.tableau_ligne("Detecte les erreurs", "Exhaustif", "Peut en rater")
pdf.tableau_ligne("Propose des corrections", "Avec exemples", "Doit chercher")
pdf.tableau_ligne("Valide les propositions", "Ne decide pas", "Approuve ou rejette")
pdf.tableau_ligne("Modifie le code", "Jamais seul", "Apres validation")
pdf.tableau_ligne("Enregistre les decisions", "Rapport JSON/HTML", "Souvent non trace")
pdf.ln(4)

pdf.texte(
    "C'est ce qu'on appelle l'IA augmentee : non pas une IA qui remplace l'humain, "
    "mais une IA qui l'aide a travailler mieux et plus vite, tout en gardant le controle."
)

pdf.ln(3)
pdf.sous_titre("Pourquoi ce principe est important")
pdf.puce(
    "Securite : un agent autonome qui modifie le code seul pourrait introduire de "
    "nouvelles erreurs ou casser des fonctionnalites existantes."
)
pdf.puce(
    "Responsabilite : le developpeur reste responsable de son code. Il doit comprendre "
    "chaque modification, pas juste l'accepter aveuglément."
)
pdf.puce(
    "Confiance : en voyant les propositions avant qu'elles soient appliquees, le "
    "developpeur apprend progressivement a ecrire du code plus sur."
)
pdf.puce(
    "Tracabilite : le rapport JSON/HTML garde un historique complet de toutes les "
    "decisions prises sur chaque PR, ce qu'un humain seul ne ferait pas systematiquement."
)

pdf.ln(3)
pdf.texte(
    "Cette demonstration montre concretement comment un agent IA peut s'integrer "
    "dans un workflow de developpement reel, en ajoutant de la valeur sans retirer "
    "le controle aux developpeurs. C'est l'avenir du developpement logiciel assiste par IA."
)

# ── Sauvegarde ───────────────────────────────────────────────────────────────
chemin_pdf = "/Users/kadidiatoutraore/Desktop/agent_ia_revue_github/guide_demo_exposer.pdf"
pdf.output(chemin_pdf)
print(f"PDF genere : {chemin_pdf}")
