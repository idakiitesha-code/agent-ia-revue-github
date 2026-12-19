import sqlite3

# ================================================================
# Fichier de démonstration — contient des erreurs volontaires
# pour tester l'agent IA de revue de code
# ================================================================


# ── FAILLE 1 : injection SQL (requête construite par concaténation) ─
def rechercher_utilisateur(connexion, nom):
    """Recherche un utilisateur par son nom. Vulnérable à l'injection SQL."""
    curseur = connexion.cursor()
    requete = "SELECT * FROM utilisateurs WHERE nom = '" + nom + "'"
    curseur.execute(requete)
    return curseur.fetchall()


# ── ERREUR 2 : variable non définie ─────────────────────────────
def calculer_remise(prix):
    """Calcule le prix après remise. La variable taux_remise n'est pas définie."""
    return prix - (prix * taux_remise)


# ── Démonstration ────────────────────────────────────────────────
def main():
    # Test base de données en mémoire
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE utilisateurs (id INTEGER, nom TEXT)")
    conn.execute("INSERT INTO utilisateurs VALUES (1, 'Alice')")
    conn.commit()

    resultats = rechercher_utilisateur(conn, "Alice")
    print("Utilisateur trouvé :", resultats)

    # Test remise (va planter — taux_remise non défini)
    print("Prix remisé :", calculer_remise(100))


if __name__ == "__main__":
    main()
