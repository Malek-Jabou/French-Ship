import random
import unicodedata

def _convertir_car_speciaux(chaine):
    chaine_normalisee = ""
    for caractere in unicodedata.normalize("NFD", chaine):
        if not unicodedata.combining(caractere):
            chaine_normalisee += caractere
    return chaine_normalisee

def evaluer_essai(essai, reponse):
    essai = essai.lower()

def obtenir_mot_pour_jouer(ensemble_mots):
    ensemble_mots_traites = set()

    for i in ensemble_mots:
        mot = i.mot
        if (len(mot) == 5):
            mot = _convertir_car_speciaux(mot)
            mot = mot.lower()
            ensemble_mots_traites.add(mot)

    return random.choice(list(ensemble_mots_traites))