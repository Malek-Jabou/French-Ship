from flask import Response, jsonify
import io
import csv
from exporter_liste import exporter_csv, exporter_json, exporter_txt


def exporter_csv(liste):
    return 1


def exporter_json(liste):
    return 2


def exporter_txt(liste):
    return 3
