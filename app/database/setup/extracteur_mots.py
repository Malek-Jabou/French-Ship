import json
from domain.mot import Mot

"""
Récupère un ensemble de mots qui ont une relation sémantique particulière
à partir d'un dictionnaire de données comprenant ces relations. Utile pour
récupérer les synonymes et les antonymes des extractions transformées de kaikki.org

@param dict_relations: le dictionnaire contenant les relations
@return:               un ensemble de mots pour la relation recherchée
"""
def _obtenir_rels_semantiques(dict_relations):
    rels_semantiques = set()
    if dict_relations is not None:
        for relation in dict_relations:
            mot_courant = relation.get("word")
            if mot_courant:
                rels_semantiques.add(relation.get("word").strip())
    
    return rels_semantiques

"""
Vérifie si une traduction est valide.

@param traduction: la traduction à vérifier.
@return:           true si valide, false sinon.
""" 
def _verifier_traduction_valide(traduction):
    liste_filtres = ["masculine singular of", "feminine singular of", "feminine of", 
                     "female equivalent", "masculine plural of", "feminine plural of", 
                     "plural of", "second-person", "first-person", "third-person", 
                     "inflection", "Alternative form", "Alternative spelling", 
                     "Archaic form", "Abbreviation", "participle of", "Synonym of", 
                     "Misspelling of", "Filter-avoidance"]

    for filtre in liste_filtres:
        if (filtre in traduction):
            return False
    return True
    
"""
Permet d'obtenir un ensemble d'objets Mot à partir d'un fichier transformé et nettoyé
des dumps de Wiktionnaire (fournis par kaikki.org).

@param fichier_extraction: le fichier JSON provenant de kaikki.org qui contient les mots de
                           Wiktionnaire à extraire.
@return:                   un ensemble d'objets Mot.
"""
def obtenir_ensemble_mots(fichier_extraction):
    ensemble_mots = set()
    types_valides_mot = ["noun", "verb", "adj", "adv"]
    
    with open(fichier_extraction, encoding="utf-8") as fichier:
        for ligne in fichier:
            entree = json.loads(ligne)
            mot = entree.get("word")
            type_mot = entree.get("pos")
            traductions = set()
            synonymes = set()
            antonymes = set()

            if " " in mot:
                continue

            if (type_mot not in types_valides_mot):
                continue

            if "senses" in entree and entree["senses"]:
                for sense in entree["senses"]:

                    traduction = sense.get("glosses", [""])[0]
                    traduction = traduction.replace(";", ",")
                    if (_verifier_traduction_valide(traduction)):
                        traductions.add(traduction)

                    donnees_synonymes = sense.get("synonyms")
                    donnees_antonymes = sense.get("antonyms")
                    synonymes.update(_obtenir_rels_semantiques(donnees_synonymes)) 
                    antonymes.update(_obtenir_rels_semantiques(donnees_antonymes))
    
            if (len(traductions) >= 1):
                ensemble_mots.add(Mot(mot, type_mot, traductions, synonymes, antonymes))

    return ensemble_mots
