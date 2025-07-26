import psycopg2
from mot import Mot
from liste_mot import ListeMot
from exercice_francais import ExerciceFrancais
from profil import Profil
from collections import defaultdict





def construire_profil(donnees):
    profil = {}
    profil["nom_utilisateur"] = donnees[0]
    profil["nom"] = donnees[1]
    profil["prenom"] = donnees[2]
    profil["pays"] = donnees[3]
    profil["photo"] = donnees[4]
    profil["biographie"] = donnees[5]
    return profil


def construire_exercice(donnees):
    exercices = {}
    choix_temp = defaultdict(lambda: defaultdict(list))
    reponses_temp = defaultdict(lambda: defaultdict(list))
    phrases = {}

    for id_phrase, phrase, id_element, position, choix, reponse in donnees:
        phrases[id_phrase] = phrase
        if choix:
            choix_temp[id_phrase][position].append(choix)
        if reponse:
            reponses_temp[id_phrase][position].append(reponse)

    for id_phrase in phrases:
        phrase = phrases[id_phrase]

        positions = sorted(set(choix_temp[id_phrase].keys()) | set(reponses_temp[id_phrase].keys()))
        liste_choix = [choix_temp[id_phrase][pos] for pos in positions]
        liste_reponses = [reponses_temp[id_phrase][pos] for pos in positions]

        exercices[id_phrase] = ExerciceFrancais(phrase, liste_choix, liste_reponses)

    return list(exercices.values())


class BaseDeDonnees:
    """
    Gère la connexion à la base de données PostgreSQL et fournit
    les opérations permettant de faire les requêtes.

    Attributs :
        connection : connexion active à la base de données ou None.

    Méthodes :
        obtenir_connection() : établit une connexion.
        deconnecter() : ferme la connexion.
        obtenir_mots() : retourne la liste des mots dans la table 'mots'.
        obtenir_mots_cinq_caracteres() : retourne la liste des mots de 5
                                         caractères dans la table 'mots'.
        obtenir_mot: retourne l'objet mot associé au mot demandé.
        obtenir_utilisateur : retourne l'utilisateur demandé

        VOUS POUVEZ AJOUTER DES FONCTIONS QUE VOUS PENSEZ NÉCESSAIRE ICI
        TODO Obtenir la liste de mots
        TODO obtenir la liste de mot pour un utilisateur spécifiquement
    """

    def __init__(self):
        self.connection = None

    def obtenir_connection(self):
        """
        Établit une connexion à la base de données
        si elle n'est pas déjà active.

        Retourne: la connexion établie.
        """
        if self.connection is None:
            self.connection = psycopg2.connect(
                database="Test_french_ship",
                user="Malek",
                password="Malek",
                host="127.0.0.1",
                port=5432
            )
        return self.connection

    def deconnecter(self):
        """
        Deconnecte la connection à la base de données
        """
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    

    def obtenir_profil(self, id_utilisateur):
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
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        donnees = curseur.fetchone()
        return Profil(donnees[1], donnees[2], donnees[3], donnees[4], donnees[5]) if donnees is not None else None

    

    

    def ajouter_utilisateur(self, nom_utilisateur, email, mot_passe):
        """
        Ajoute un utilisateur a la base de données. Retourne le id créé ou bien
        -1 en cas d'échec
        """
        requete = (
            """
            INSERT INTO utilisateurs (nom_utilisateur, email, mot_passe)
            VALUES (%s, %s, %s) RETURNING id_utilisateur;
            """
        )
        try:
            curseur = self.connection.cursor()
            curseur.execute(requete, (nom_utilisateur, email, mot_passe))
            id_utilisateur = curseur.fetchone()[0]
            self.connection.commit()
            return id_utilisateur

        except Exception as e:
            self.connection.rollback()
            return -1

    def ajouter_profil(self, id, profil):
        requete = (
            """
            INSERT INTO profil (id_utilisateur, nom, prenom, pays, photo, biographie)
            VALUES ( %s, %s, %s, %s, %s, %s);
            """
        )
        try:
            curseur = self.connection.cursor()
            curseur.execute(requete, (id, profil.nom, profil.prenom,
                            profil.pays, profil.chemin_photo,
                            profil.biographie))
            self.connection.commit()
            return True

        except Exception as e:
            self.connection.rollback()
            return False

    def modifier_profil(self, id, profil):
        requete = (
            """
            UPDATE profil
            SET nom = %s, prenom = %s, pays = %s, biographie = %s
            WHERE id_utilisateur = %s
            """
        )
        try:
            curseur = self.connection.cursor()
            curseur.execute(requete, (profil.nom, profil.prenom,
                            profil.pays, profil.biographie, id))
            self.connection.commit()
            return True

        except Exception as e:
            self.connection.rollback()
            return False

    def obtenir_exercices_francais(self):
        """
        Obtient l'ensemble des exercices de la base de données
        """
        # TODO: TEST LA FONCTION: j'ai pas encore de valeur pour tester cette fonction
        requete = (
            """
            SELECT
                pe.id_phrase_exemple,
                pe.phrase,
                ep.id_element,
                ep.position,
                cp.choix,
                rp.reponse
            FROM phrase_exemples pe
            LEFT JOIN elements_phrase ep ON ep.id_phrase_exemple = pe.id_phrase_exemple
            LEFT JOIN choix_phrases cp ON cp.id_element = ep.id_element
            LEFT JOIN reponses_phrases rp ON rp.id_element = ep.id_element
            ORDER BY pe.id_phrase_exemple, ep.position;
            """
        )
        try:
            curseur = self.connection.cursor()
            curseur.execute(requete, ())
            donnees_exercice = curseur.fetchall()
            return construire_exercice(donnees_exercice)

        except Exception as e:
            print(e)
            self.connection.rollback()
            return False

    def retirer_compte(self, id_utilisateur):
        """
        Retirer tous les données liées à un utilisateur
        """
        try:
            curseur = self.connection.cursor()

            # retirer la liste de révision
            curseur.execute("DELETE FROM revision_mots WHERE id_utilisateur = %s", (id_utilisateur,))

            # retirer les listes
            curseur.execute("DELETE FROM listes_de_mots WHERE id_utilisateur = %s", (id_utilisateur,))

            # retirer profil
            curseur.execute("DELETE FROM profil WHERE id_utilisateur = %s", (id_utilisateur, ))

            # retirer utilisateur
            curseur.execute("DELETE FROM utilisateurs WHERE id_utilisateur = %s", (id_utilisateur, ))

            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            return False