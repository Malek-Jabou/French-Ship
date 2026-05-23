from domain.liste_mot import ListeMot
from database.query_modules.requetes_mots import obtenir_mot_complet

def utilisateur_possede_liste(connexion, id_liste, id_utilisateur_donne):
    requete = ("""
        SELECT id_utilisateur FROM listes_de_mots WHERE id_liste = %s
    """)
    curseur = connexion.cursor()
    curseur.execute(requete, (id_liste, ))
    id_utilisateur_liste = curseur.fetchone()[0]
    return id_utilisateur_donne == id_utilisateur_liste
        
def liste_contient_mots(connexion, id_liste):
    requete = ("""
        SELECT EXISTS (
            SELECT * FROM mots_listes WHERE id_liste = %s
        );
    """)
    curseur = connexion.cursor()
    curseur.execute(requete, (id_liste, ))
    resultat = curseur.fetchone()[0]
    return resultat   


def obtenir_listes_mot_utilisateur(connexion, id_utilisateur):
    """
    Retourne les listes de mots qu'un utilisateur possède
    """
    requete = (
        """
        SELECT id_liste, titre
        FROM listes_de_mots
        WHERE id_utilisateur = %s
        """
    )
    curseur = connexion.cursor()
    curseur.execute(requete, (id_utilisateur, ))
    donnees = curseur.fetchall()
    return [ListeMot(id, titre, []) for (id, titre) in donnees]

def obtenir_liste_complete(connexion, id_liste):
    # Get le titre
    requete = (
        """
        SELECT titre
        FROM listes_de_mots
        WHERE id_liste = %s
        """
    )
    curseur = connexion.cursor()
    curseur.execute(requete, (id_liste, ))
    resultat = curseur.fetchone()
    if not resultat:
        return None
    titre = resultat[0]
    requete = (
        """
        SELECT mot_francais, type_mot
        FROM mots_listes
        WHERE id_liste = %s
        """
    )
    curseur.execute(requete, (id_liste, ))
    mots_info = curseur.fetchall()
    mots = []
    for mot, type_mot in mots_info:
        mot_obj = obtenir_mot_complet(connexion, mot, type_mot)
        if mot_obj:
            mots.append(mot_obj)
    return ListeMot(id_liste, titre, mots)

def creer_liste_mots(connexion, id_utilisateur, titre):
    """
    Creer une nouvelle liste de mot dans la base de donnée
    return le id de la liste si l'insertition a reussit, -1 sinon
    """
    try:
        requete = (
            """
            INSERT INTO listes_de_mots (id_utilisateur, titre)
            VALUES (%s, %s)
            RETURNING id_liste;
            """
        )
        curseur = connexion.cursor()
        curseur.execute(requete, (id_utilisateur, titre, ))
        id_liste = curseur.fetchone()[0]
    except Exception as e:
        connexion.rollback()
        return -1

    connexion.commit()
    return id_liste

def supprimer_liste_mots(connexion, id_utilisateur, id_liste):
    """
    Supprimer la liste de mot de la base de donnée
    return True si la suppression a reussit, faux sinon
    """
    try:
        requete = (
            """
            DELETE FROM listes_de_mots
            WHERE id_utilisateur = %s AND id_liste = %s;
            """
        )
        curseur = connexion.cursor()
        curseur.execute(requete, (id_utilisateur, id_liste))

    except Exception as e:
        connexion.rollback()
        return False

    connexion.commit()
    return True

def copier_liste_mots(connexion, id_nouvelle_liste, mots):
    try:
        curseur = connexion.cursor()
        for m in mots:
            mot_str = m.mot
            type_mot = m.type_mot
            curseur.execute("INSERT INTO mots_listes (mot_francais, type_mot, id_liste) VALUES (%s, %s, %s);", (mot_str, type_mot, id_nouvelle_liste))
        connexion.commit()
        return True
    except Exception as e:
        connexion.rollback()
        return False

def ajouter_mot_liste(connexion, mot, type_mot, id_liste):
    """
    Ajoute un mot a une liste de mots s'il est present dans la base de données
    Retourne True si l'operation à réussit
    """
    requete = (
        """
        INSERT INTO mots_listes (mot_francais, type_mot, id_liste)
        VALUES (%s, %s, %s);
        """
    )
    try:
        curseur = connexion.cursor()
        curseur.execute(requete, (mot, type_mot, id_liste))
        connexion.commit()
        return True

    except Exception as e:
        print(f"[ERREUR] Impossible d'ajouter le mot '{mot}' ({type_mot}) à la liste {id_liste} : {e}")
        connexion.rollback()
        return False

def supprimer_mot_liste(connexion, mot, type_mot, id_liste):
    """
    Retirer le mot d'une liste de mot
    """
    requete = (
        """
        DELETE FROM mots_listes
        WHERE id_liste = %s AND type_mot = %s AND mot_francais = %s;
        """
    )
    try:
        curseur = connexion.cursor()
        curseur.execute(requete, (id_liste, type_mot, mot))
        connexion.commit()
        return True

    except Exception as e:
        connexion.rollback()
        return False