import sys


class Mot:
    # mot | type | traduction | synonymes | antonymes
    def __init__(self, mot, type, traduction, synonymes, antonymes, exemple):
        self.mot = mot
        self.type = type
        self.traduction = traduction
        self.synonymes = synonymes
        self.antonymes = antonymes
        self.exemple = exemple


def obtenir_mots():
    ensemble_mots = {}
    for ligne in sys.stdin:
        ligne = ligne.strip()
        mot_l = ligne.split('|')
        mot = Mot(mot_l[0], mot_l[1], mot_l[2], mot_l[3], mot_l[4], "")
        cle = mot.mot
        if cle in ensemble_mots:
            mot_actuel = ensemble_mots[cle]
            if len(mot.traduction) > len(mot_actuel.traduction):
                # remplace si la nouvelle defintion est plus grande
                ensemble_mots[cle] = mot
        else:
            ensemble_mots[cle] = mot
    return ensemble_mots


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
            traduction varchar(255) not null,
            synonymes varchar(255),
            antonymes varchar(255),
            exemples varchar(255),
            PRIMARY KEY (mot_francais, type_mot)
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


def creer_insert(ensemble_mots):
    creation_insert = ""
    for mot in ensemble_mots.values():
        creation_insert += f'INSERT INTO mots (mot_francais, type_mot,' \
                             'traduction, synonymes, antonymes, exemple) ' \
                             'VALUES ({mot.mot}, {mot.type}, ' \
                             '{mot.traduction}, {mot.synonymes}, )' \
                             '{mot.antonymes}, {mot.exemples}'
    return creation_insert

# INSERT INTO tablename (id, username, password, level, email) 
#                VALUES (1, 'John', 'qwerty', 5, 'john@mail.com') 
# ON CONFLICT (id) DO UPDATE SET 
#  id=EXCLUDED.id, username=EXCLUDED.username,
# password=EXCLUDED.password, level=EXCLUDED.level,email=EXCLUDED.email


def creer_script_sql():
    with open('script_bd_french-ship.sql', 'w') as fichier_sql:
        fichier_sql.write(creer_table())
        fichier_sql.write(creer_insert())
        fichier_sql.write(creer_vues())


def main():
    print(creer_table())
    # ensemble_mots = obtenir_mots()
    # ajouter_exemple(ensemble_mots)
    # creer_script_sql()


main()
