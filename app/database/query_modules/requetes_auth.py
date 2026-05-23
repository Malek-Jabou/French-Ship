import bcrypt

def verifier_authentification(connexion, nom_utilisateur_courriel, mot_de_passe):
    requete = ("""
        SELECT id_utilisateur, hachage_mot_passe FROM utilisateurs
        WHERE nom_utilisateur = %s OR email = %s;
    """)
    curseur = connexion.cursor()
    curseur.execute(requete, (nom_utilisateur_courriel, nom_utilisateur_courriel, ))
    donnees = curseur.fetchone()

    if not donnees:
        return -1
    
    id_utilisateur = donnees[0]
    hachage_mot_passe = donnees[1]

    if not bcrypt.checkpw(mot_de_passe.encode("utf-8"), hachage_mot_passe.encode("utf-8")):
        return -1
    else:
        return id_utilisateur

