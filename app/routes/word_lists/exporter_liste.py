from flask import Response, jsonify
from io import StringIO
import json
import csv


def exporter_csv(liste):
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=["mot", "type", "traductions"])
    writer.writeheader()
    for mot in liste.mots:
        writer.writerow({
                "mot": mot.mot,
                "type": mot.type_mot,
                "traductions": ', '.join(mot.traductions)
            })
    contenu_csv = output.getvalue()
    output.close()
    return jsonify({
        "valide": True,
        "nomFichier": f'liste_{liste.title}.csv',
        "typeFichier": "text/csv",
        "donnees": contenu_csv
        })


def exporter_json(liste):
    dictionnaire_liste = liste.convertir_vers_dictionnaire()
    contenu_json = json.dumps(dictionnaire_liste, ensure_ascii=False, indent=2)
    return jsonify({
        "valide": True,
        "nomFichier": f'liste_{liste.title}.json',
        "typeFichier": "application/json",
        "donnees": contenu_json
        })


def exporter_txt(liste):
    return jsonify({
        "valide": True,
        "nomFichier": f'liste_{liste.title}.txt',
        "typeFichier": "text/plain",
        "donnees": str(liste)
        })
