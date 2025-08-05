from domain.profil import Profil

def _construire_profil(donnees):
    profil = {}
    profil["nom_utilisateur"] = donnees[0]
    profil["nom"] = donnees[1]
    profil["prenom"] = donnees[2]
    profil["pays"] = donnees[3]
    profil["photo"] = donnees[4]
    profil["biographie"] = donnees[5]
    return profil

def obtenir_profil(connexion, id_utilisateur):
    """
    Retourne le profil d'un utilisateur, on None si
    l'utilisateur n'est pas dans la base de données
    """
    requete = (
        """
        SELECT u.nom_utilisateur, p.nom, p.prenom, p.pays,
                p.photo, p.biographie
        FROM utilisateurs u
        JOIN profil p ON p.id_utilisateur = u.id_utilisateur
        where u.id_utilisateur = %s
        """
    )
    curseur = connexion.cursor()
    curseur.execute(requete, (id_utilisateur, ))
    donnees = curseur.fetchone()
    return _construire_profil(donnees) if donnees is not None else None

def ajouter_utilisateur(connexion, nom_utilisateur, email, mot_passe):
    """
    Ajoute un utilisateur a la base de données. Retourne le id créé ou bien
    -1 en cas d'échec
    """
    requete = (
        """
        INSERT INTO utilisateurs (nom_utilisateur, email, hachage_mot_passe)
        VALUES (%s, %s, %s) RETURNING id_utilisateur;
        """
    )
    try:
        curseur = connexion.cursor()
        curseur.execute(requete, (nom_utilisateur, email, mot_passe))
        id_utilisateur = curseur.fetchone()[0]
        connexion.commit()
        return id_utilisateur

    except Exception as e:
        connexion.rollback()
        return -1

def ajouter_profil(connexion, id, profil):
    requete = (
        """
        INSERT INTO profil (id_utilisateur, nom, prenom, pays, photo, biographie)
        VALUES ( %s, %s, %s, %s, %s, %s);
        """
    )
    try:
        curseur = connexion.cursor()
        curseur.execute(requete, (id, profil.nom, profil.prenom,
                        profil.pays, profil.chemin_photo,
                        profil.biographie))
        connexion.commit()
        return True

    except Exception as e:
        connexion.rollback()
        return False

def modifier_profil(connexion, id, profil):
    requete = (
        """
        UPDATE profil
        SET nom = %s, prenom = %s, pays = %s, biographie = %s
        WHERE id_utilisateur = %s
        """
    )
    try:
        curseur = connexion.cursor()
        curseur.execute(requete, (profil.nom, profil.prenom,
                        profil.pays, profil.biographie, id))
        connexion.commit()
        return True

    except Exception as e:
        connexion.rollback()
        return False

def retirer_compte(connexion, id_utilisateur):
    """
    Retirer tous les données liées à un utilisateur
    """
    try:
        curseur = connexion.cursor()

        # retirer la liste de révision
        curseur.execute("DELETE FROM revision_mots WHERE id_utilisateur = %s", (id_utilisateur,))

        # retirer les listes
        curseur.execute("DELETE FROM listes_de_mots WHERE id_utilisateur = %s", (id_utilisateur,))

        # retirer profil
        curseur.execute("DELETE FROM profil WHERE id_utilisateur = %s", (id_utilisateur, ))

        # retirer utilisateur
        curseur.execute("DELETE FROM utilisateurs WHERE id_utilisateur = %s", (id_utilisateur, ))

        connexion.commit()
        return True
    except Exception as e:
        connexion.rollback()
        return False