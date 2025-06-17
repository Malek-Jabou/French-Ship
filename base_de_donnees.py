import psycopg2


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
                user="Nicolas",
                password="Nicolas",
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

    def obtenir_mots(self):
        """
        Retourne l'ensemble des mots de la base de données

        Retourne: Une liste de chaine de caractère contenant
                  l'ensemble des mots de la base de données
        """
        requete = "SELECT mot_francais FROM mots"
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete)
        donnees = curseur.fetchall()
        self.deconnecter()
        return [mot[0] for mot in donnees]

    def obtenir_mots_cinq_caracteres(self):
        """
        Retourne l'ensemble des mots à 5 caractères
                 de la base de données

        Retourne: Une liste de chaine de caractère contenant
                  l'ensemble des mots respectant cette contrainte
        """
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

    def obtenir_mot(self):


    def obtenir_utilisateur(self):
        return 0 # TODO

    def obtenir_liste_mot(self):
        return 0 # TODO
