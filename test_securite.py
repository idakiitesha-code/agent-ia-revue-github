def calculer_total(prix, quantite):
    # Erreur volontaire : la variable remise n'est pas définie.
    total = prix * quantite
    return total - remise


def afficher_facture():
    prix = 1000
    quantite = 3

    total = calculer_total(prix, quantite)
    print("Total à payer :", total)


afficher_facture()

