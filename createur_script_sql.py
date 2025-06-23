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
from base_de_donnees import BaseDeDonnees


def creer_table():
    bd = BaseDeDonnees()
    connection = bd.obtenir_connection()
    curseur = connection.cursor()
    curseur.execute("""
        CREATE TABLE utilisateurs (
            id_utilisateur integer not null,
            nom_utilisateur varchar(50) not null unique,
            email varchar(50) not null unique,
            mot_passe varchar(50) not null,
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
            id_liste integer not null,
            titre varchar(50),
            PRIMARY KEY (id_liste)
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
        CREATE TABLE listes_utilisateur (
            id_utilisateur integer not null,
            id_liste integer not null,
            PRIMARY KEY (id_utilisateur, id_liste),
            FOREIGN KEY (id_utilisateur) references utilisateurs(id_utilisateur) ON DELETE CASCADE,
            FOREIGN KEY (id_liste) references listes_de_mots(id_liste) ON DELETE CASCADE
        );
    """)
    connection.commit()
    print("-- Insertion des tables --> OK")
    bd.deconnecter()


def ajouter_attribut_mot(attribut, valeur, mot, table_attribut, table_liaison):
    bd = BaseDeDonnees()
    connection = bd.obtenir_connection()
    curseur = connection.cursor()
    curseur.execute(f"""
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
        """)
    connection.commit()
    bd.deconnecter()


def ajouter_traduction(traduction, mot):
    ajouter_attribut_mot(
        "traduction",
        traduction,
        mot,
        "traductions",
        "mots_traductions"
    )


def ajouter_synonyme(synonyme, mot):
    ajouter_attribut_mot(
        "synonyme",
        synonyme,
        mot,
        "synonymes",
        "mots_synonymes"
    )


def ajouter_antonyme(antonyme, mot):
    ajouter_attribut_mot(
        "antonyme",
        antonyme,
        mot,
        "antonymes",
        "mots_antonymes"
    )


def ajouter_exemple(id, exemple, mot):
    bd = BaseDeDonnees()
    connection = bd.obtenir_connection()
    curseur = connection.cursor()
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
    connection.commit()
    bd.deconnecter()


def corriger_strings(string):
    string_corrige = string.replace("'", "''")
    string_corrige = string_corrige.replace("œ", "oe")
    return string_corrige


def inserer_mots(mot):
    mot.mot = corriger_strings(mot.mot)
    bd = BaseDeDonnees()
    connection = bd.obtenir_connection()
    curseur = connection.cursor()
    curseur.execute("""
    INSERT INTO mots (mot_francais, type_mot)
    VALUES (%s, %s)
    ON CONFLICT DO NOTHING;
    """, (mot.mot, mot.type_mot))
    connection.commit()
    bd.deconnecter()

    for traduction in mot.traductions:
        traduction_corrige = corriger_strings(traduction)
        ajouter_traduction(traduction_corrige, mot)

    for synonyme in mot.synonymes:
        synonyme_corrige = corriger_strings(synonyme)
        ajouter_synonyme(synonyme_corrige, mot)

    for antonyme in mot.antonymes:
        antonyme_corrige = corriger_strings(antonyme)
        ajouter_antonyme(antonyme_corrige, mot)

    for exemple in mot.exemples_phrase:
        contenu_corrige = corriger_strings(exemple.contenu)
        ajouter_exemple(exemple.id, contenu_corrige, mot)
    print(f"-- Insertion du mot {mot.mot} -- Ok")


def script_sql(ensemble_mots):
    creer_table()
    for mot in ensemble_mots:
        inserer_mots(mot)


def main():
    ensemble_mots = obtenir_ensemble_mots("kaikki.org-dictionary-French.json")
    ajouter_exemples_phrases("fra_sentences.tsv", ensemble_mots)
    script_sql(ensemble_mots)


main()
