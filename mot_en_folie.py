import random
import unicodedata
import extracteur_mots

def _convertir_car_speciaux(chaine):
    chaine_normalisee = ""
    for caractere in unicodedata.normalize("NFD", chaine):
        if not unicodedata.combining(caractere):
            chaine_normalisee += caractere
    return chaine_normalisee

def valider_essai(essai):
    return len(essai) == 5 and essai.isalpha()

def evaluer_essai(essai, reponse):
    essai = essai.lower()[:5]






def obtenir_mot_pour_jouer(liste_mots):
    ensemble_mots_traites = {
        mot_actuel.mot.lower() for mot_actuel in liste_mots
        if (len(mot_actuel.mot) == 5 and mot_actuel.mot.isalpha())
    }

    return _convertir_car_speciaux(random.choice(list(ensemble_mots_traites)))