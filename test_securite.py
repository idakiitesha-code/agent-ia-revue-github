import hashlib

def hasher_mot_de_passe(mdp):
    # Faille intentionnelle : SHA1 est faible
    return hashlib.sha1(mdp.encode()).hexdigest()

def diviser(a, b):
    return a / b

print(hasher_mot_de_passe("monmotdepasse"))
