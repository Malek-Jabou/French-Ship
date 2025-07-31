from flask import Response, jsonify
import io
import csv


def exporter_csv(liste):
    output = StringIO()
    writer = csv.DictWriter(output)
    writer.writeheader(["mot", "type", "traductions"])
    for mot in liste.mots:
        writer.writerows([
                mot.mot,
                mot.type_mot
                ', '.join(mot.traductions)
            ])
    contenu_csv = output.getvalue()
    output.close()
    return jsonify({
        "valide": True,
        "nomFichier": f'liste_{liste.title}.json',
        "typeFichier": "text/csv",
        "donnees": contenu_csv
        })


def exporter_json(liste):
    return jsonify({
        "valide": True,
        "nomFichier": f'liste_{liste.title}.json',
        "typeFichier": "application/json",
        "donnees": jsonify(liste)
        })


def exporter_txt(liste):
    return jsonify({
        "valide": True,
        "nomFichier": f'liste_{liste.title}.txt',
        "typeFichier": "text/plain",
        "donnees": str(liste)
        })
