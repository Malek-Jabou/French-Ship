import psycopg2


def construire_mot(resultat):
    mot = resultat[0]
    type_mot = resultat[1]
    traductions = resultat[2]
    synonymes = resultat[3]
    antonymes = resultat[4]
    return Mot(mot, type_mot, traductions, synonymes, antonymes)


class BaseDeDonnees:
    def __init__(self):
        self.connection = None

    def obtenir_connection(self):
        if self.connection is None:
            self.connection = psycopg2.connect(
                database="Test_french_ship",
                user="Nicolas",
                password="Nicolas",
                host="127.0.0.1",
                port=5432
            )
        return self.connection

    def deconnecter(self):
        if self.connection is not None:
            self.connection.close()

    def obtenir_mots(self):
        requete = "SELECT mot_francais FROM mots"
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete)
        donnees = curseur.fetchall()
        self.deconnecter()
        return [mot[0] for mot in donnees]

    def obtenir_mots_cinq_caracteres(self):
        requete = (
            "SELECT mot_francais "
            "FROM mots "
            "WHERE LENGTH(mot_francais) = 5"
        )
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete)
        donnees = curseur.fetchall()
        self.deconnecter()
        return [mot[0] for mot in donnees]


bd = BaseDeDonnees()
bd.obtenir_mots()
