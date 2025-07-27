from domain.mot import Mot

def _construire_mot(donnees):
    """
    Construit un objet Mot a partir des données reçu en paramètre
    les données doivents respectées le format suivant:
    "mot, type_mot, traduction, synonyme, antonyme, exemple"

    Retourne: Un objet mot remplis des informations fournies par données
    """
    if not donnees:
        return None
    traductions = set()
    synonymes = set()
    antonymes = set()
    exemples_phrase = set()
    for mot, type_mot, traduction, synonyme, antonyme, exemple in donnees:
        if traduction:
            traductions.add(traduction)
        if synonyme:
            synonymes.add(synonyme)
        if antonyme:
            antonymes.add(antonyme)
        if exemple:
            exemples_phrase.add(exemple)
    mot = Mot(mot, type_mot, traductions, synonymes, antonymes)
    mot.exemples_phrase = exemples_phrase
    return mot

def obtenir_mots(connexion):
        """
        Retourne une liste des mots de la base de données
        """
        requete = "SELECT mot_francais FROM mots"
        curseur = connexion.cursor()
        curseur.execute(requete)
        donnees = curseur.fetchall()
        return [mot[0] for mot in donnees]

def obtenir_apercu_mots(connexion):
    """
    Retourne une liste contenant [mot, type_mot]
    des mots de la base de données
    """
    requete = "SELECT mot_francais, type_mot FROM mots"
    curseur = connexion.cursor()
    curseur.execute(requete)
    donnees = curseur.fetchall()
    return [[mot[0], mot[1]] for mot in donnees]

def obtenir_apercu_mots_recherche(connexion,  mot):
    """
    Retourne une liste d'au maximum 10 éléments
    contenant [mot, type_mot] des mots de la base de données
    """
    requete = (
        "SELECT mot_francais, type_mot from "
        "mots where mot_francais like %s LIMIT 10"
        )
    curseur = connexion.cursor()
    pattern = mot + '%'
    curseur.execute(requete, (pattern, ))
    donnees = curseur.fetchall()
    return [[mot[0], mot[1]] for mot in donnees]

def obtenir_mots_cinq_caracteres(connexion):
    """
    Retourne une liste des mots à 5 caractères
                de la base de données
    """
    requete = (
        "SELECT mot_francais "
        "FROM mots "
        "WHERE LENGTH(mot_francais) = 5"
    )
    curseur = connexion.cursor()
    curseur.execute(requete)
    donnees = curseur.fetchall()
    return [mot[0] for mot in donnees]

def obtenir_mot_complet(connexion, mot, type):
    """
    Retourne l'objet mot associé au mot et son type
                fourni en paramètre.

    Retourne: l'objet mot contenant ses traductions,
                synonymes, antonymes et ses exemples de phrases
                s'il y a lieu.
    """
    requete = (
        """
        SELECT m.mot_francais, m.type_mot, t.traduction, s.synonyme,
                a.antonyme, e.exemple
        FROM mots m
        LEFT JOIN mots_traductions mt ON m.mot_francais = mt.mot_francais
            AND m.type_mot = mt.type_mot
        LEFT JOIN traductions t ON mt.id_traduction = t.id_traduction
        LEFT JOIN mots_synonymes ms ON m.mot_francais = ms.mot_francais
            AND m.type_mot = ms.type_mot
        LEFT JOIN synonymes s ON ms.id_synonyme = s.id_synonyme
        LEFT JOIN mots_antonymes ma ON m.mot_francais = ma.mot_francais
            AND m.type_mot = ma.type_mot
        LEFT JOIN antonymes a ON ma.id_antonyme = a.id_antonyme
        LEFT JOIN mots_exemples me ON m.mot_francais = me.mot_francais
            AND m.type_mot = me.type_mot
        LEFT JOIN exemples e ON me.id_exemple = e.id_exemple
        WHERE m.mot_francais = %s AND m.type_mot = %s
        """
    )
    curseur = connexion.cursor()
    curseur.execute(requete, (mot, type))
    donnees = curseur.fetchall()
    return _construire_mot(donnees)