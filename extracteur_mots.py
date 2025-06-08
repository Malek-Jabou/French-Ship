import json

def obtenir_nymes(donnees):
    nymes = ""
    if donnees is not None:
        for x in donnees:
            mot_courant = x.get("word")
            if mot_courant:
                nymes += (x.get("word")) + ", "
        nymes = nymes.strip()
        nymes = nymes[:-1]
        return nymes if nymes else "empty"
    else:
        return "empty"

pos = ["noun", "verb", "adj", "adv"]

conjugaisons = ["masculine singular of", "feminine singular of", "female equivalent", "masculine plural of", "feminine plural of", "plural of", "second-person", "first-person", "third-person", "inflection"]

with open("kaikki.org-dictionary-French.json", encoding="utf-8") as f:
    id = 0
    for line in f:
        id += 1
        entry = json.loads(line)
        mot = entry.get("word")
        type_mot = entry.get("pos")
        definition = ""
        synonymes = ""
        antonymes = ""

        if "senses" in entry and entry["senses"]:
            definition = entry["senses"][0].get("glosses", [""])[0]
            donnees_synonymes = entry["senses"][0].get("synonyms")
            donnees_antonymes = entry["senses"][0].get("antonyms")
            synonymes = obtenir_nymes(donnees_synonymes)
            antonymes = obtenir_nymes(donnees_antonymes)

        if (type_mot not in pos or not definition.strip()):
            id -= 1
            continue

        valid_word = True
        for y in conjugaisons:
            if (y in definition):
                valid_word = False
                id -= 1
                break
        if (valid_word):
            print(str(id) + "|" + mot + "|" + type_mot + "|" + definition + "|" + synonymes + "|" + antonymes)
