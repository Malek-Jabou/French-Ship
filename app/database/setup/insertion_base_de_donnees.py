"""createur_script_sql

    Script générant le script sql nécessaire à la création
    de la base de données.

    Auteur: Nicolas Roy
    Dernière modification: 16 Juillet 2025
"""
from database.setup.extracteur_mots import obtenir_ensemble_mots
from database.setup.extracteur_phrases import ajouter_exemples_phrases
import database.base_de_donnees as base_de_donnees
import database.query_modules.requetes_listes_mots as rq_listes_mots
import database.query_modules.requetes_profil as rq_profil
from domain.mot import Mot
from domain.profil import Profil
import bcrypt
from datetime import date, timedelta

def creer_table(connexion):
    curseur = connexion.cursor()
    curseur.execute("""
        CREATE TABLE utilisateurs (
            id_utilisateur SERIAL not null,
            nom_utilisateur varchar(50) not null unique,
            email varchar(50) not null unique,
            hachage_mot_passe varchar(100) not null,
            PRIMARY KEY (id_utilisateur)
        );
    """)
    curseur.execute("""
        CREATE TABLE profil (
            id_utilisateur integer not null,
            nom varchar(50) not null,
            prenom varchar(50) not null,
            pays varchar(50),
            photo varchar(255),
            biographie varchar(255),
            PRIMARY KEY (id_utilisateur),
            FOREIGN KEY (id_utilisateur) references utilisateurs(id_utilisateur) ON DELETE CASCADE
        );
    """)

    curseur.execute("""
        CREATE TABLE listes_de_mots (
            id_liste SERIAL not null,
            id_utilisateur integer NOT NULL,
            titre varchar(50),
            PRIMARY KEY (id_liste),
            FOREIGN KEY (id_utilisateur) REFERENCES utilisateurs(id_utilisateur) ON DELETE CASCADE,
            UNIQUE (id_utilisateur, titre)
        );
    """)

    curseur.execute("""
        CREATE TABLE mots (
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (mot_francais, type_mot)
        );
    """)

    curseur.execute("""
        CREATE TABLE traductions (
            id_traduction SERIAL not null,
            traduction text,
            PRIMARY KEY (id_traduction)
        );
    """)

    curseur.execute("""
        CREATE TABLE mots_traductions (
            id_traduction integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_traduction, mot_francais, type_mot),
            FOREIGN KEY (id_traduction) references traductions(id_traduction) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );
    """)

    curseur.execute("""
        CREATE TABLE synonymes (
            id_synonyme SERIAL not null,
            synonyme text,
            PRIMARY KEY (id_synonyme)
        );
    """)

    curseur.execute("""
        CREATE TABLE mots_synonymes (
            id_synonyme integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_synonyme, mot_francais, type_mot),
            FOREIGN KEY (id_synonyme) references synonymes(id_synonyme) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );
    """)

    curseur.execute("""
        CREATE TABLE antonymes (
            id_antonyme SERIAL not null,
            antonyme text,
            PRIMARY KEY (id_antonyme)
        );
    """)

    curseur.execute("""
        CREATE TABLE mots_antonymes (
            id_antonyme integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_antonyme, mot_francais, type_mot),
            FOREIGN KEY (id_antonyme) references antonymes(id_antonyme) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );
    """)

    curseur.execute("""
        CREATE TABLE exemples (
            id_exemple integer not null,
            exemple text,
            PRIMARY KEY (id_exemple)
        );
    """)

    curseur.execute("""
        CREATE TABLE mots_exemples (
            id_exemple integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_exemple, mot_francais, type_mot),
            FOREIGN KEY (id_exemple) references exemples(id_exemple) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );
    """)

    curseur.execute("""
        CREATE TABLE mots_listes (
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            id_liste integer not null,
            PRIMARY KEY (mot_francais, type_mot, id_liste),
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE,
            FOREIGN KEY (id_liste) references listes_de_mots(id_liste) ON DELETE CASCADE
        );
    """)

    curseur.execute("""
        CREATE TABLE phrase_exemples (
            id_phrase_exemple SERIAL,
            phrase TEXT NOT NULL,
            PRIMARY KEY (id_phrase_exemple)
        );
    """)

    curseur.execute("""
        CREATE TABLE revision_mots (
            id_utilisateur integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            facteur_aisance real not null,
            intervalle_revision real not null,
            date_prochaine_revision timestamp not null,
            PRIMARY KEY (id_utilisateur, mot_francais, type_mot),
            FOREIGN KEY (id_utilisateur) references utilisateurs(id_utilisateur) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );
    """)           

    curseur.execute("""
        CREATE TABLE elements_phrase (
            id_element SERIAL PRIMARY KEY,
            id_phrase_exemple INTEGER NOT NULL REFERENCES phrase_exemples(id_phrase_exemple),
            position INTEGER NOT NULL
        );
    """)

    curseur.execute("""
        CREATE TABLE choix_phrases (
            id_choix SERIAL PRIMARY KEY,
            id_element INTEGER NOT NULL REFERENCES elements_phrase(id_element),
            choix TEXT NOT NULL
        );
    """)

    curseur.execute("""
        CREATE TABLE reponses_phrases (
            id_reponse SERIAL PRIMARY KEY,
            id_element INTEGER NOT NULL REFERENCES elements_phrase(id_element),
            reponse TEXT NOT NULL
        );
    """)

    curseur.execute("""
    CREATE TABLE mot_du_jour (
        date_assignation DATE PRIMARY KEY,
        mot_francais VARCHAR(50) NOT NULL,
        type_mot VARCHAR(10) NOT NULL,
        UNIQUE (mot_francais, type_mot),
        FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
    );
    """)

    connexion.commit()
    print("-- Insertion des tables --> OK")


def ajouter_attribut_mot(attribut, valeur, mot, table_attribut, table_liaison, curseur):
    requete = f"""
        WITH insertion AS (
            INSERT INTO {table_attribut} ({attribut})
            VALUES (%s)
            ON CONFLICT DO NOTHING
            RETURNING id_{attribut}
        )

        INSERT INTO {table_liaison} (id_{attribut}, mot_francais, type_mot)
        SELECT id_{attribut}, %s, %s
        FROM insertion
        UNION
        SELECT id_{attribut}, %s, %s
        FROM {table_attribut}
        WHERE {attribut} = %s
        ON CONFLICT DO NOTHING;
    """
    curseur.execute(
        requete,
        (valeur, mot.mot, mot.type_mot, mot.mot, mot.type_mot, valeur)
    )


def ajouter_traduction(traduction, mot, curseur):
    ajouter_attribut_mot(
        "traduction",
        traduction,
        mot,
        "traductions",
        "mots_traductions",
        curseur
    )


def ajouter_synonyme(synonyme, mot, curseur):
    ajouter_attribut_mot(
        "synonyme",
        synonyme,
        mot,
        "synonymes",
        "mots_synonymes",
        curseur
    )


def ajouter_antonyme(antonyme, mot, curseur):
    ajouter_attribut_mot(
        "antonyme",
        antonyme,
        mot,
        "antonymes",
        "mots_antonymes",
        curseur
    )


def ajouter_exemple(id, exemple, mot, curseur):
    curseur.execute("""
        WITH insertion_exemple AS (
            INSERT INTO exemples (id_exemple, exemple)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING
            RETURNING id_exemple
        )

        INSERT INTO mots_exemples (id_exemple, mot_francais, type_mot)
        SELECT id_exemple, %s, %s
        FROM insertion_exemple
        UNION
        SELECT id_exemple, %s, %s
        FROM exemples WHERE exemple = %s
        ON CONFLICT DO NOTHING;
        """, (id, exemple, mot.mot, mot.type_mot, mot.mot, mot.type_mot, exemple))


def corriger_strings(string):
    string_corrige = string.replace("'", "''")
    string_corrige = string_corrige.replace("œ", "oe")
    return string_corrige


def inserer_mots(mot, curseur):
    mot.mot = corriger_strings(mot.mot)
    curseur.execute("""
    INSERT INTO mots (mot_francais, type_mot)
    VALUES (%s, %s)
    ON CONFLICT DO NOTHING;
    """, (mot.mot, mot.type_mot))

    for traduction in mot.traductions:
        traduction_corrige = corriger_strings(traduction)
        ajouter_traduction(traduction_corrige, mot, curseur)

    for synonyme in mot.synonymes:
        synonyme_corrige = corriger_strings(synonyme)
        ajouter_synonyme(synonyme_corrige, mot, curseur)

    for antonyme in mot.antonymes:
        antonyme_corrige = corriger_strings(antonyme)
        ajouter_antonyme(antonyme_corrige, mot, curseur)

    for exemple in mot.exemples_phrase:
        contenu_corrige = corriger_strings(exemple.contenu)
        ajouter_exemple(exemple.id, contenu_corrige, mot, curseur)
    print(f"-- Insertion du mot {mot.mot} -- Ok")


def script_sql(connexion, ensemble_mots):
    creer_table(connexion)
    curseur = connexion.cursor()

    for mot in ensemble_mots:
        inserer_mots(mot, curseur)

    current_date = date.today()
    for i, mot in enumerate(ensemble_mots):
        date_assignation = current_date + timedelta(days=i)
        try:
            curseur.execute("""
                INSERT INTO mot_du_jour (date_assignation, mot_francais, type_mot)
                VALUES (%s, %s, %s)
                ON CONFLICT DO NOTHING;
            """, (date_assignation, mot.mot, mot.type_mot))
        except Exception as e:
            print(f"[!] Failed to insert mot_du_jour for {mot.mot}: {e}")

    connexion.commit()


def creer_liste_mot_test(connexion, id_test):
    id_liste = rq_listes_mots.creer_liste_mots(connexion, id_test, "test")
    print(id_liste)
    mots = [Mot('zygote', 'noun', None, None, None),
            Mot('sport', 'noun', None, None, None),
            Mot('éventail', 'noun', None, None, None)]
    for mot in mots:
        if (not rq_listes_mots.ajouter_mot_liste(connexion, mot.mot, mot.type_mot, id_liste)):
            print(f"Erreur lors de ajout du mot {mot.mot} dans la liste test")
        else:
            print(f'-- Ajout du mot {mot.mot} dans la liste test -- OK')


def ajouter_utilisateur_test(connexion):
    id_test = rq_profil.ajouter_utilisateur(connexion, "test", "test@test.test", bcrypt.hashpw(b"test", bcrypt.gensalt(12)).decode("utf-8"))
    print(id_test)
    if id_test != -1:
        print("-- Ajout du l'utilisateur test -- OK")

        p = Profil("Nom", "Prenom", "Pays", "/images/profil/test.png",
                   "Ici est placé une magnifique biographie.")
        rq_profil.ajouter_profil(connexion, id_test, p)
        print("-- Création du profil test -- OK")
        creer_liste_mot_test(connexion, id_test)
    else:
        print("Erreur lors de l'ajout du profil test")
        exit(1)


def ajouter_exercices(connexion, fichier_exercices):
    """
        Ajoute des exercices de francais dans la bd,
        le fichier doit respecter le format suivant:
        <phrase> || choix de réponse || réponse

        ex:
        Le ___ est ___ la table. || chat, tomate, cheval | sur, derrière, chez || chat | sur
    """
    with open(fichier_exercices, encoding="utf-8") as fichier:
        curseur = connexion.cursor()
        for ligne in fichier:
            element = ligne.split('||')
            phrase = element[0]
            element_choix = element[1].split('|')
            element_reponse = element[2].split('|')
            phrase_trim = phrase.strip()
            phrase_corrige = corriger_strings(phrase_trim)
            requete = f"""
                INSERT into phrase_exemples (phrase) values (%s)
                returning id_phrase_exemple
            """
            curseur.execute(requete, (phrase_corrige, ))
            id_phrase = curseur.fetchone()[0]
            position = 0
            for sous_element_choix in element_choix:
                choix = sous_element_choix.split(',')
                for c in choix:
                    c_strip = c.strip()
                    c_corrige = corriger_strings(c_strip)
                    requete = f"""
                        INSERT into elements_phrase (id_phrase_exemple, position) values (%s, %s)
                        returning id_element
                    """
                    curseur.execute(requete, (id_phrase, position))
                    id_element = curseur.fetchone()[0]
                    requete = f"""
                        INSERT into choix_phrases (id_element, choix) values (%s, %s)
                    """
                    curseur.execute(requete, (id_element, c_corrige))
                position += 1

            position = 0
            for sous_element_reponse in element_reponse:
                reponses = sous_element_reponse.split(',')
                for r in reponses:
                    r_strip = r.strip()
                    r_corrige = corriger_strings(r_strip)
                    requete = f"""
                        INSERT into elements_phrase (id_phrase_exemple, position) values (%s, %s)
                        returning id_element
                    """
                    curseur.execute(requete, (id_phrase, position))
                    id_element = curseur.fetchone()[0]
                    requete = f"""
                        INSERT into reponses_phrases (id_element, reponse) values (%s, %s)
                    """
                    curseur.execute(requete, (id_element, r_corrige))
                position += 1

        connexion.commit()


def main():
    connexion = base_de_donnees.obtenir_connexion_unique_bd()
    ensemble_mots = obtenir_ensemble_mots("app/database/setup/kaikki.org-dictionary-French.json")
    ajouter_exemples_phrases("app/database/setup/fra_sentences.tsv", ensemble_mots)
    script_sql(connexion, ensemble_mots)
    ajouter_utilisateur_test(connexion)
    ajouter_exercices(connexion, "app/database/setup/exercice_francais.txt")
    connexion.close()


main()
