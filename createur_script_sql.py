import sys


class Mot:
    # mot | type | traduction | synonymes | antonymes
    def __init__(self, mot, type, traduction, synonymes, antonymes):
        self.mot = mot
        self.type = type
        self.traduction = traduction
        self.synonymes = synonymes
        self.antonymes = antonymes


def obtenir_mots():
    ensemble_mots = {}
    for ligne in sys.stdin:
        ligne = ligne.strip()
        mot_l = ligne.split('|')
        mot = Mot(mot_l[0], mot_l[1], mot_l[2], mot_l[3], mot_l[4])
        cle = mot.mot
        if cle in ensemble_mots:
            mot_actuel = ensemble_mots[cle]
            if len(mot.traduction) > len(mot_actuel.traduction):
                # remplace si la nouvelle defintion est plus grande
                ensemble_mots[cle] = mot
        else:
            ensemble_mots[cle] = mot
    return ensemble_mots


def creer_script_sql():
    with open('script.sql', 'w') as fichier_sql:
        fichier_sql.write(creer_table())
        fichier_sql.write(creer_insert())
        fichier_sql.write(creer_vues())


def main():
    ensemble_mots = obtenir_mots()
    creer_script_sql()


main()
