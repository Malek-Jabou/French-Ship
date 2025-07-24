import psycopg2
from mot import Mot
from datetime import datetime, timedelta
from liste_mot import ListeMot
from revision_mot import RevisionMot
from exercice_francais import ExerciceFrancais
from profil import Profil
from collections import defaultdict


def construire_mot(donnees):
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
            self.connection = None

    def obtenir_mots(self):
        """
        Retourne une liste des mots de la base de données
        """
        requete = "SELECT mot_francais FROM mots"
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete)
        donnees = curseur.fetchall()
        self.deconnecter()
        return [mot[0] for mot in donnees]

    def obtenir_apercu_mots(self):
        """
        Retourne une liste contenant [mot, type_mot]
        des mots de la base de données
        """
        requete = "SELECT mot_francais, type_mot FROM mots"
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete)
        donnees = curseur.fetchall()
        self.deconnecter()
        return [[mot[0], mot[1]] for mot in donnees]

    def obtenir_apercu_mots_recherche(self,  mot):
        """
        Retourne une liste d'au maximum 10 éléments
        contenant [mot, type_mot] des mots de la base de données
        """
        requete = (
            "SELECT mot_francais, type_mot from "
            "mots where mot_francais like %s LIMIT 10"
            )
        self.obtenir_connection()
        curseur = self.connection.cursor()
        pattern = mot + '%'
        curseur.execute(requete, (pattern, ))
        donnees = curseur.fetchall()
        self.deconnecter()
        return [[mot[0], mot[1]] for mot in donnees]

    def obtenir_mots_cinq_caracteres(self):
        """
        Retourne une liste des mots à 5 caractères
                 de la base de données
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

    def obtenir_mot(self, mot, type):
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
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (mot, type))
        donnees = curseur.fetchall()
        self.deconnecter()
        return construire_mot(donnees)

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
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        donnees = curseur.fetchone()
        self.deconnecter()
        return Profil(donnees[1], donnees[2], donnees[3], donnees[4], donnees[5]) if donnees is not None else None

    def obtenir_nombre_mot_revise(self, id_utilisateur):
        """
        Retourne le nombre de mot revisé par un utilisateur
        """
        requete = ("""
            SELECT COUNT(id_utilisateur)
            from revision_mots
            where id_utilisateur = %s;
        """)
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        donnee = curseur.fetchone()
        self.deconnecter()
        return donnee[0]

    def ajouter_mot_pour_revision(self, id_utilisateur, revision_mot):

        requete = ("""
            INSERT INTO revision_mots VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (id_utilisateur, mot_francais, type_mot)
            DO NOTHING
        """)
    
        date_prochaine_revision = datetime.now() + timedelta(days=revision_mot.intervalle_revision)
        timestamp_prochaine_revision = date_prochaine_revision.strftime('%Y-%m-%d %H:%M:%S')
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(
            requete, 
            (id_utilisateur, revision_mot.obj_mot.mot, 
            revision_mot.obj_mot.type_mot, revision_mot.facteur_aisance,
            revision_mot.intervalle_revision, timestamp_prochaine_revision)
        )
        
        self.connection.commit()
        self.deconnecter()

    def mettre_a_jour_mot_revision(self, id_utilisateur, prochaine_revision):
        requete = ("""
            UPDATE revision_mots
            SET facteur_aisance = %s,
                intervalle_revision = %s,
                date_prochaine_revision = %s
            WHERE id_utilisateur = %s and mot_francais = %s 
                and type_mot = %s and 
                LOCALTIMESTAMP > date_prochaine_revision;
        """)

        date_prochaine_revision = datetime.now() + timedelta(days=prochaine_revision.intervalle_revision)
        timestamp_prochaine_revision = date_prochaine_revision.strftime('%Y-%m-%d %H:%M:%S')

        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, ( 
            prochaine_revision.facteur_aisance,
            prochaine_revision.intervalle_revision,
            timestamp_prochaine_revision,
            id_utilisateur,
            prochaine_revision.obj_mot.mot,
            prochaine_revision.obj_mot.type_mot
        ))
        self.connection.commit()
        self.deconnecter()


    def existe_pret_a_reviser(self, id_utilisateur):
        requete = ("""
            SELECT EXISTS (
	            SELECT mot_francais, type_mot, facteur_aisance, intervalle_revision FROM revision_mots 
                WHERE id_utilisateur = %s and LOCALTIMESTAMP > date_prochaine_revision
            );
        """)
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        resultat = (curseur.fetchone())[0]
        self.deconnecter() 
        return resultat

    def obtenir_mots_a_reviser(self, id_utilisateur):
        requete = ("""
            SELECT mot_francais, type_mot, facteur_aisance, intervalle_revision FROM revision_mots 
            WHERE id_utilisateur = %s and LOCALTIMESTAMP > date_prochaine_revision
        """)
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        donnees = curseur.fetchall()
        self.deconnecter()
        mots_revision = []
        for (mot_fr, type_mot, facteur_aisance, intervalle_revision) in donnees:
            obj_mot = self.obtenir_mot(mot_fr, type_mot)
            mots_revision.append(RevisionMot(obj_mot, facteur_aisance, intervalle_revision))
        return mots_revision 

    def reinitialiser_apprentissage(self, id_utilisateur):
        requete = (
            """
            DELETE FROM revision_mots
            WHERE id_utilisateur = %s
            """
        )
        try:
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (id_utilisateur, ))
            self.connection.commit()
            return True

        except Exception as e:
            print(e)
            self.connection.rollback()
            return False
        finally:
            self.deconnecter()

    def utilisateur_possede_liste(self, id_liste, id_utilisateur_donne):
        requete = ("""
            SELECT id_utilisateur FROM listes_de_mots WHERE id_liste = %s
        """)
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_liste, ))
        id_utilisateur_liste = curseur.fetchone()[0]
        return id_utilisateur_donne == id_utilisateur_liste
        
    def liste_contient_mots(self, id_liste):
        requete = ("""
            SELECT EXISTS (
                SELECT * FROM mots_listes WHERE id_liste = %s
            );
        """)
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_liste, ))
        resultat = curseur.fetchone()[0]
        self.deconnecter()
        return resultat   
    

    def obtenir_listes_mot_utilisateur(self, id_utilisateur):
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
        self.obtenir_connection()
        curseur = self.connection.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        donnees = curseur.fetchall()
        self.deconnecter()
        return [ListeMot(id, titre, []) for (id, titre) in donnees]

    def obtenir_liste_complete(self, id_liste):
        # Get le titre
        requete = (
            """
            SELECT titre
            FROM listes_de_mots
            WHERE id_liste = %s
            """
        )
        self.obtenir_connection()
        curseur = self.connection.cursor()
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
        self.deconnecter()
        mots = []
        for mot, type_mot in mots_info:
            mot_obj = self.obtenir_mot(mot, type_mot)
            if mot_obj:
                mots.append(mot_obj)
        return ListeMot(id_liste, titre, mots)

    def creer_liste_mots(self, id_utilisateur, titre):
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
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (id_utilisateur, titre, ))
            id_liste = curseur.fetchone()[0]
        except Exception as e:
            self.connection.rollback()
            return -1

        self.connection.commit()
        self.deconnecter()
        return id_liste

    def supprimer_liste_mots(self, id_utilisateur, id_liste):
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
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (id_utilisateur, id_liste))

        except Exception as e:
            self.connection.rollback()
            return False

        self.connection.commit()
        self.deconnecter()
        return True

    def ajouter_mot_liste(self, mot, type_mot, id_liste):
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
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (mot, type_mot, id_liste))
            self.connection.commit()
            return True

        except Exception as e:
            print(f"[ERREUR] Impossible d'ajouter le mot '{mot}' ({type_mot}) à la liste {id_liste} : {e}")
            self.connection.rollback()
            return False

        finally:
            self.deconnecter()

    def supprimer_mot_liste(self, mot, type_mot, id_liste):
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
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (id_liste, type_mot, mot))
            self.connection.commit()
            return True

        except Exception as e:
            self.connection.rollback()
            return False
        finally:
            self.deconnecter()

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
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (nom_utilisateur, email, mot_passe))
            id_utilisateur = curseur.fetchone()[0]
            self.connection.commit()
            return id_utilisateur

        except Exception as e:
            self.connection.rollback()
            return -1
        finally:
            self.deconnecter()

    def ajouter_profil(self, id, profil):
        requete = (
            """
            INSERT INTO profil (id_utilisateur, nom, prenom, pays, photo, biographie)
            VALUES ( %s, %s, %s, %s, %s, %s);
            """
        )
        try:
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (id, profil.nom, profil.prenom,
                            profil.pays, profil.chemin_photo,
                            profil.biographie))
            self.connection.commit()
            return True

        except Exception as e:
            self.connection.rollback()
            return False
        finally:
            self.deconnecter()

    def modifier_profil(self, id, profil):
        requete = (
            """
            UPDATE profil
            SET nom = %s, prenom = %s, pays = %s, biographie = %s
            WHERE id_utilisateur = %s
            """
        )
        try:
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, (profil.nom, profil.prenom,
                            profil.pays, profil.biographie, id))
            self.connection.commit()
            return True

        except Exception as e:
            self.connection.rollback()
            return False
        finally:
            self.deconnecter()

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
            self.obtenir_connection()
            curseur = self.connection.cursor()
            curseur.execute(requete, ())
            donnees_exercice = curseur.fetchall()
            return construire_exercice(donnees_exercice)

        except Exception as e:
            print(e)
            self.connection.rollback()
            return False
        finally:
            self.deconnecter()

    def retirer_compte(self, id_utilisateur):
        """
        Retirer tous les données liées à un utilisateur
        """
        try:
            self.obtenir_connection()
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
        finally:
            self.deconnecter()

    def copier_liste_mots(self, id_nouvelle_liste, mots):
          try:
              self.obtenir_connection()
              curseur = self.connection.cursor()
              for m in mots:
                  mot_str = m.mot
                  type_mot = m.type_mot
                  curseur.execute("INSERT INTO mots_listes (mot_francais, type_mot, id_liste) VALUES (%s, %s, %s);", (mot_str, type_mot, id_nouvelle_liste))
              self.connection.commit()
              return True
          except Exception as e:
              self.connection.rollback()
              return False
          finally:
              self.deconnecter()