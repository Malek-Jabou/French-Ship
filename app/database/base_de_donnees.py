import psycopg2
from domain.exercice_francais import ExerciceFrancais
from collections import defaultdict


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
    Gère la connexion à la base de données PostgreSQL.

    Attributs :
        connection : connexion active à la base de données ou None.

    Méthodes :
        obtenir_connection() : établit une connexion.
        deconnecter() : ferme la connexion.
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