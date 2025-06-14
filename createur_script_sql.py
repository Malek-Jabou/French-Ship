"""createur_script_sql

    Script générant le script sql nécessaire à la création
    de la base de données.

    TODO: Actuellement, elle ne permet pas de créer les liste de mots
          par défaut que le système devrait avoir.

    Auteur: Nicolas Roy
    Dernière modification: 10 Juin 2025
"""
from extracteur_mots import obtenir_ensemble_mots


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
            FOREIGN KEY (id_traduction) references traductions(id_traduction) ON DELETE CASCADE
            FOREIGN KEY (mot_francais) references mots(mot_francais) ON DELETE CASCADE
            FOREIGN KEY (type_mot) references mots(type_mot) ON DELETE CASCADE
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
            FOREIGN KEY (id_synonyme) references synonymes(id_synonyme) ON DELETE CASCADE
            FOREIGN KEY (mot_francais) references mots(mot_francais) ON DELETE CASCADE
            FOREIGN KEY (type_mot) references mots(type_mot) ON DELETE CASCADE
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
            FOREIGN KEY (id_antonyme) references antonymes(id_antonyme) ON DELETE CASCADE
            FOREIGN KEY (mot_francais) references mots(mot_francais) ON DELETE CASCADE
            FOREIGN KEY (type_mot) references mots(type_mot) ON DELETE CASCADE
        );

        CREATE TABLE exemples (
            id_exemple SERIAL not null,
            exemple text,
            PRIMARY KEY (id_exemple)
        );

        CREATE TABLE mots_exemples (
            id_exemple integer not null,
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            PRIMARY KEY (id_exemple, mot_francais, type_mot),
            FOREIGN KEY (id_exemple) references exemples(id_exemple) ON DELETE CASCADE
            FOREIGN KEY (mot_francais) references mots(mot_francais) ON DELETE CASCADE
            FOREIGN KEY (type_mot) references mots(type_mot) ON DELETE CASCADE
        );

        CREATE TABLE mots_listes (
            mot_francais varchar(50) not null,
            type_mot varchar(10) not null,
            id_liste integer not null,
            PRIMARY KEY (mot_francais, type_mot, id_liste),
            FOREIGN KEY (mot_francais) references mots(id_mot) ON DELETE CASCADE,
            FOREIGN KEY (type_mot) references mots(id_mot) ON DELETE CASCADE,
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
                ON CONFLICT ({attribut}) DO NOTHING
                RETURNING id_{attribut}
            )

            INSERT INTO {table_liaison} (id_{attribut}, mot_francais, type_mot)
            SELECT id_{attribut}, '{mot.mot}', '{mot.type_mot}'
            FROM insertion_{attribut}
            UNION
            SELECT id_{attribut}, '{mot.mot}', '{mot.type_mot}'
            FROM {table_attribut} WHERE {attribut} = '{valeur}'
            ON CONFLICT DO NOTHING
            """


def ajouter_traduction(traduction, mot):
    return f"""
            WITH insertion_traduction AS (
                INSERT INTO traductions (traduction)
                VALUES ('{traduction}')
                ON CONFLICT (traduction) DO NOTHING
                RETURNING id_traduction
            )

            INSERT INTO mots_traductions (id_traduction, mot_francais, type_mot)
            SELECT id_traduction, '{mot.mot}', '{mot.type_mot}'
            FROM insertion_traduction
            UNION
            SELECT id_traduction, '{mot.mot}', '{mot.type_mot}'
            FROM traductions WHERE traduction = '{traduction}'
            ON CONFLICT DO NOTHING
            """


def ajouter_synonyme(synonyme, mot):
    return f'WITH insertion_synonyme AS ( \n' \
            'INSERT INTO synonymes (synonyme) \n' \
            'VALUES ({synonyme}) \n' \
            'ON CONFLICT (synonyme) DO NOTHING \n' \
            'RETURNING id_synonyme \n\n' \
            'INSERT INTO mots_synonymes (id_synonyme,' \
            'mot_francais, type_mot) \n' \
            'SELECT id_synonyme, {mot.mot}, {mot.type_mot}' \
            ' FROM insertion_synonyme \n' \
            'UNION \n' \
            'SELECT id_synonyme, {mot.mot}, {mot.type_mot}' \
            ' FROM synonymes \n WHERE synonyme = {synonyme} \n' \
            'ON CONFLICT DO NOTHING \n '


def ajouter_antonyme(antonyme, mot):
    return f'WITH insertion_antonyme AS ( \n' \
            'INSERT INTO antonymes (antonyme) \n' \
            'VALUES ({antonyme}) \n' \
            'ON CONFLICT (antonyme) DO NOTHING \n' \
            'RETURNING id_antonyme \n\n' \
            'INSERT INTO mots_antonymes (id_antonyme,' \
            'mot_francais, type_mot) \n' \
            'SELECT id_antonyme, {mot.mot}, {mot.type_mot}' \
            ' FROM insertion_antonyme \n' \
            'UNION \n' \
            'SELECT id_antonyme, {mot.mot}, {mot.type_mot}' \
            ' FROM antonymes \n WHERE antonyme = {antonyme} \n' \
            'ON CONFLICT DO NOTHING \n '


def ajouter_exemple(exemple, mot):
    return f'WITH insertion_exemple AS ( \n' \
            'INSERT INTO exemples (exemple) \n' \
            'VALUES ({exemple}) \n' \
            'ON CONFLICT (exemple) DO NOTHING \n' \
            'RETURNING id_exemple \n\n' \
            'INSERT INTO mots_exemples (id_exemple,' \
            'mot_francais, type_mot) \n' \
            'SELECT id_exemple, {mot.mot}, {mot.type_mot}' \
            ' FROM insertion_exemple \n' \
            'UNION \n' \
            'SELECT id_exemple, {mot.mot}, {mot.type_mot}' \
            ' FROM exemples \n WHERE exemple = {exemple} \n' \
            'ON CONFLICT DO NOTHING \n '


def inserer_mots(ensemble_mots):
    insertions_mot = ""
    for mot in ensemble_mots.values():
        creation_insertion += f'INSERT INTO mots (mot_francais, type_mot) \n' \
                             '         VALUES ({mot.mot}, {mot.type}) \n' \
                             'ON CONFLICT DO NOTHING; \n'

        for traduction in mot.traductions:
            creation_insertion += ajouter_traduction(traduction, mot)

        for synonyme in mot.synonymes:
            creation_insertion += ajouter_synonyme(synonyme, mot)

        for antonyme in mot.antonymes:
            creation_insertion += ajouter_antonyme(antonyme, mot)

        # for exemple in mot.exemples:
        #    creation_insertion += ajouter_exemple(exemple, mot)

def creer_insertion(ensemble_mots):
    creation_insertion = ""
    creation_insertion += inserer_mots(ensemble_mots)
    return creation_insertion


def creer_script_sql(ensemble_mots):
    with open('script_bd_french-ship.sql', 'w') as fichier_sql:
        fichier_sql.write(creer_table())
        fichier_sql.write(creer_insertion(ensemble_mots))


def main():
    ensemble_mots = obtenir_ensemble_mots("kaikki.org-dictionary-French.json")
    creer_script_sql(ensemble_mots)
    # creer_script_sql(ensemble_mots)

    # print(set(ensemble_mots))
    # print(creer_table())
    # ensemble_mots = obtenir_mots()
    # ajouter_exemple(ensemble_mots)


main()
