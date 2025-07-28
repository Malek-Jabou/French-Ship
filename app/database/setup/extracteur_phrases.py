from domain.exemple_phrase import ExemplePhrase
from collections import defaultdict

def filtrer_phrase(phrase):
    phrase_filtree = phrase.lower()
    liste_caracteres_filtres = [',', '«', '»', '"', '!', '.', '?', ":", "''", "l'", "l’"]
    for charactere in liste_caracteres_filtres:
        phrase_filtree = phrase_filtree.replace(charactere, "")

    return phrase_filtree

def ajouter_exemples_phrases(fichier_phrases, ensemble_mots):
    fichier = open(fichier_phrases)
    phrases = fichier.readlines()
    fichier.close()

    dict_mots_recherches = defaultdict(list)
    for obj_mot in ensemble_mots:
        dict_mots_recherches[obj_mot.mot].append(obj_mot)

    for phrase in phrases:
        phrase = phrase.strip().split("\t")

        if len(phrase) < 3:
            continue

        # id + contenu de la phrase
        phrase = ExemplePhrase(phrase[0], phrase[2]) 

        phrase_filtree = filtrer_phrase(phrase.contenu)
        mots = phrase_filtree.split(" ")
        mots = set(filter(None, mots))
        
        if len(mots) > 1 :
            for mot in mots:
                if mot in dict_mots_recherches:
                    for obj_mot in dict_mots_recherches[mot]:
                        if (len(obj_mot.exemples_phrase) < 10):
                            obj_mot.exemples_phrase.add(phrase)