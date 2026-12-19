import sqlite3
import os
import  sys

# ================================================================
# Fichier de démonstration — contient 5 erreurs volontaires
# pour tester l'agent IA de revue de code
# ================================================================


# ── ERREUR 1 : injection SQL (concaténation de chaîne) ──────────
# Bandit détecte que la requête est construite avec + au lieu de
# paramètres préparés → risque d'injection SQL (CWE-89)
def rechercher_utilisateur(connexion, nom):
    curseur = connexion.cursor()
    requete = "SELECT * FROM utilisateurs WHERE nom = '" + nom + "'"
    curseur.execute(requete)
    return curseur.fetchall()


# ── ERREUR 2 : mot de passe stocké en clair dans le code ────────
# Bandit détecte un mot de passe codé en dur dans le source (CWE-259)
def connexion_admin():
    password = "admin1234"
    print("Connexion avec :", password)


# ── ERREUR 3 : variable non définie ─────────────────────────────
# Ruff (F821) détecte que taux_remise n'est jamais déclarée
def calculer_remise(prix):
    return prix - (prix * taux_remise)


# ── ERREUR 4 : import non utilisé ───────────────────────────────
# Ruff (F401) détecte que sys est importé mais jamais utilisé
def afficher_info():
    print("Répertoire :", os.getcwd())


# ── ERREUR 5 : ligne trop longue ────────────────────────────────
# Ruff (E501) détecte que la ligne dépasse 79 caractères
def description():
    texte = "Ceci est une description très longue qui dépasse la limite recommandée de 79 caractères par ligne en Python."
    return texte


# ── Point d'entrée ──────────────────────────────────────────────
def main():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE utilisateurs (id INTEGER, nom TEXT)")
    conn.execute("INSERT INTO utilisateurs VALUES (1, 'Alice')")
    conn.commit()

    print("Résultat :", rechercher_utilisateur(conn, "Alice"))
    connexion_admin()
    print("Remise :", calculer_remise(100))
    afficher_info()
    print(description())


if __name__ == "__main__":
    main()
