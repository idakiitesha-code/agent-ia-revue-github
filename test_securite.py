import sqlite3

# ================================================================
# Fichier de démonstration — contient des erreurs volontaires
# pour tester l'agent IA de revue de code
# ================================================================


# ── FAILLE 1 : injection SQL (requête construite par concaténation) ─
# Bandit détecte que la requête est construite avec + au lieu de
# paramètres préparés → risque d'injection SQL (CWE-89)
def rechercher_utilisateur(connexion, nom):
    """Recherche un utilisateur par son nom. Vulnérable à l'injection SQL."""
    curseur = connexion.cursor()
  #  requete = "SELECT * FROM utilisateurs WHERE nom = '" + nom + "'"
   # curseur.execute(requete)
    requete = "SELECT * FROM utilisateurs WHERE nom = ?"
    curseur.execute(requete, (nom,))
    return curseur.fetchall()


# ── ERREUR 2 : variable non définie ─────────────────────────────
# Ruff détecte que taux_remise est utilisée sans jamais être déclarée (F821)
def calculer_remise(prix):
    """Calcule le prix après remise. La variable taux_remise n'est pas définie."""
    taux_remise = 0.1
    return prix - (prix * taux_remise)
    #return prix - (prix * taux_remise)


# ── Démonstration ────────────────────────────────────────────────
def main():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE utilisateurs (id INTEGER, nom TEXT)")
    conn.execute("INSERT INTO utilisateurs VALUES (1, 'Alice')")
    conn.commit()

    resultats = rechercher_utilisateur(conn, "Alice")
    print("Utilisateur trouvé :", resultats)

    print("Prix remisé :", calculer_remise(100))


if __name__ == "__main__":
    main()
