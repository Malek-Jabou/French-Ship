import random
from unicodedata import normalize, combining
from collections import Counter
from enum import Enum

class CouleurEssai(Enum):
    VERT = "#39C539"
    JAUNE = "#FFD70F"
    GRIS = "#A0A0A0"


def verifier_essai_gagnant(resultat_essai):
    for i in resultat_essai:
        if i != CouleurEssai.VERT:
            return False
    return True

def evaluer_essai(essai, reponse):
    essai = essai.lower()
    occ_caracteres_rep = Counter(reponse)
    resultat_essai = [""] * len(reponse)

    # Il faut parcourir toutes les lettres aux bonnes places en premier pour empêcher
    # les faux résultats positifs
    for i in range(len(resultat_essai)):
        if essai[i] == reponse[i]:
            resultat_essai[i] = CouleurEssai.VERT
            occ_caracteres_rep[essai[i]] -= 1

    # Toutes les lettres restantes ne peuvent être que des lettres jaunes
    for i in range(len(resultat_essai)):
        if resultat_essai[i]:
            continue
        elif occ_caracteres_rep[essai[i]] > 0:
            resultat_essai[i] = CouleurEssai.JAUNE
            occ_caracteres_rep[essai[i]] -= 1
        else:
            resultat_essai[i] = CouleurEssai.GRIS

    return resultat_essai

def valider_essai(essai):
    return len(essai) == 5 and essai.isalpha()
    
def obtenir_mot_pour_jouer(liste_mots):
    ensemble_mots_traites = {
        mot_actuel.mot.lower() for mot_actuel in liste_mots
        if (len(mot_actuel.mot) == 5 and mot_actuel.mot.isalpha())
    }

    return _normaliser_accents(random.choice(list(ensemble_mots_traites)))

def _normaliser_accents(chaine):
    chaine_normalisee = ""
    for caractere in normalize("NFD", chaine):
        if not combining(caractere):
            chaine_normalisee += caractere
    return chaine_normalisee