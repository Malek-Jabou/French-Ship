"""createur_script_sql

    Script générant le script sql nécessaire à la création
    de la base de données.

    TODO: Actuellement, elle ne permet pas de créer les liste de mots
          par défaut que le système devrait avoir.

    Auteur: Nicolas Roy
    Dernière modification: 10 Juin 2025
"""
from extracteur_mots import obtenir_ensemble_mots
from extracteur_phrases import ajouter_exemples_phrases
import time


def creer_table():
    creation_table = """
        CREATE TABLE utilisateurs (
            id_utilisateur integer not null,
            nom_utilisateur varchar(50) not null unique,
            email varchar(50) not null unique,
            mot_passe varchar(50) not null,
            PRIMARY KEY (id_utilisateur)
        );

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

        CREATE TABLE listes_de_mots (
            id_liste integer not null,
            titre varchar(50),
            PRIMARY KEY (id_liste)
        );

        CREATE TABLE mots (
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (mot_francais, type_mot)
        );

        CREATE TABLE traductions (
            id_traduction SERIAL not null,
            traduction text,
            PRIMARY KEY (id_traduction)
        );

        CREATE TABLE mots_traductions (
            id_traduction integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_traduction, mot_francais, type_mot),
            FOREIGN KEY (id_traduction) references traductions(id_traduction) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );

        CREATE TABLE synonymes (
            id_synonyme SERIAL not null,
            synonyme text,
            PRIMARY KEY (id_synonyme)
        );

        CREATE TABLE mots_synonymes (
            id_synonyme integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_synonyme, mot_francais, type_mot),
            FOREIGN KEY (id_synonyme) references synonymes(id_synonyme) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );

        CREATE TABLE antonymes (
            id_antonyme SERIAL not null,
            antonyme text,
            PRIMARY KEY (id_antonyme)
        );

        CREATE TABLE mots_antonymes (
            id_antonyme integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_antonyme, mot_francais, type_mot),
            FOREIGN KEY (id_antonyme) references antonymes(id_antonyme) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );

        CREATE TABLE exemples (
            id_exemple integer not null,
            exemple text,
            PRIMARY KEY (id_exemple)
        );

        CREATE TABLE mots_exemples (
            id_exemple integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_exemple, mot_francais, type_mot),
            FOREIGN KEY (id_exemple) references exemples(id_exemple) ON DELETE CASCADE,
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE
        );

        CREATE TABLE mots_listes (
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            id_liste integer not null,
            PRIMARY KEY (mot_francais, type_mot, id_liste),
            FOREIGN KEY (mot_francais, type_mot) REFERENCES mots(mot_francais, type_mot) ON DELETE CASCADE,
            FOREIGN KEY (id_liste) references listes_de_mots(id_liste) ON DELETE CASCADE
        );

        CREATE TABLE listes_utilisateur (
            id_utilisateur integer not null,
            id_liste integer not null,
            PRIMARY KEY (id_utilisateur, id_liste),
            FOREIGN KEY (id_utilisateur) references utilisateurs(id_utilisateur) ON DELETE CASCADE,
            FOREIGN KEY (id_liste) references listes_de_mots(id_liste) ON DELETE CASCADE
        );
    """
    return creation_table


def ajouter_attribut_mot(attribut, valeur, mot, table_attribut, table_liaison):
    return f"""
        WITH insertion_{attribut} AS (
            INSERT INTO {table_attribut} ({attribut})
            VALUES ('{valeur}')
            ON CONFLICT DO NOTHING
            RETURNING id_{attribut}
        )

        INSERT INTO {table_liaison} (id_{attribut}, mot_francais, type_mot)
        SELECT id_{attribut}, '{mot.mot}', '{mot.type_mot}'
        FROM insertion_{attribut}
        UNION
        SELECT id_{attribut}, '{mot.mot}', '{mot.type_mot}'
        FROM {table_attribut} WHERE {attribut} = '{valeur}'
        ON CONFLICT DO NOTHING;
        """


def ajouter_traduction(traduction, mot):
    return ajouter_attribut_mot(
        "traduction",
        traduction,
        mot,
        "traductions",
        "mots_traductions"
    )


def ajouter_synonyme(synonyme, mot):
    return ajouter_attribut_mot(
        "synonyme",
        synonyme,
        mot,
        "synonymes",
        "mots_synonymes"
    )


def ajouter_antonyme(antonyme, mot):
    return ajouter_attribut_mot(
        "antonyme",
        antonyme,
        mot,
        "antonymes",
        "mots_antonymes"
    )


def ajouter_exemple(id, exemple, mot):
    return f"""
        WITH insertion_exemple AS (
            INSERT INTO exemples (id_exemple, exemple)
            VALUES ({id}, '{exemple}')
            ON CONFLICT DO NOTHING
            RETURNING id_exemple
        )

        INSERT INTO mots_exemples (id_exemple, mot_francais, type_mot)
        SELECT id_exemple, '{mot.mot}', '{mot.type_mot}'
        FROM insertion_exemple
        UNION
        SELECT id_exemple, '{mot.mot}', '{mot.type_mot}'
        FROM exemples WHERE exemple = '{exemple}'
        ON CONFLICT DO NOTHING;
        """


def corriger_strings(string):
    string_corrige = string.replace("'", "''")
    string_corrige = string_corrige.replace("œ", "oe")
    return string_corrige


def inserer_mots(mot):
    insertions_mots = ""
    mot.mot = corriger_strings(mot.mot)
    insertions_mots += f"""
    INSERT INTO mots (mot_francais, type_mot)
    VALUES ('{mot.mot}', '{mot.type_mot}')
    ON CONFLICT DO NOTHING;
    """
    for traduction in mot.traductions:
        traduction = corriger_strings(traduction)
        insertions_mots += ajouter_traduction(traduction, mot)

    for synonyme in mot.synonymes:
        synonyme = corriger_strings(synonyme)
        insertions_mots += ajouter_synonyme(synonyme, mot)

    for antonyme in mot.antonymes:
        antonyme = corriger_strings(antonyme)
        insertions_mots += ajouter_antonyme(antonyme, mot)

    for exemple in mot.exemples_phrase:
        contenu_corrige = corriger_strings(exemple.contenu)
        insertions_mots += ajouter_exemple(exemple.id, contenu_corrige, mot)
    return insertions_mots


def creer_insertion(ensemble_mots):
    creation_insertion = ""
    creation_insertion += inserer_mots(ensemble_mots)
    return creation_insertion


def creer_script_sql(ensemble_mots):
    with open('script_bd_french-ship.sql', 'w') as fichier_sql:
        fichier_sql.write(creer_table())
        for mot in ensemble_mots:
            print(f'ajout du mot {mot.mot}')
            fichier_sql.write(creer_insertion(mot))


def main():
    ensemble_mots = obtenir_ensemble_mots("kaikki.org-dictionary-French.json")
    ajouter_exemples_phrases("fra_sentences.tsv", ensemble_mots)
    creer_script_sql(ensemble_mots)


main()
