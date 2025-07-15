class Mot:

    def __init__(self, mot, type_mot, traductions, synonymes, antonymes, exemples_phrase = None):
        self.mot = mot
        self.type_mot = type_mot
        self.traductions = traductions
        self.synonymes = synonymes
        self.antonymes = antonymes
        self.exemples_phrase = exemples_phrase if exemples_phrase is not None else set()


    def __eq__(self, autre):
        return isinstance(autre, Mot) and (self.mot == autre.mot and self.type_mot == autre.type_mot)
    
    def __hash__(self):
        return hash((self.mot, self.type_mot))
    
    def __str__(self):
        return f'{self.mot}|{self.type_mot}|{self.traductions}|{self.synonymes}|{self.antonymes}'
    
    def convertir_vers_dictionnaire(self):
        return {
            "mot": self.mot,
            "type_mot": self.type_mot,
            "traductions": list(self.traductions),
            "synonymes": list(self.synonymes),
            "antonymes": list(self.antonymes),
            "exemples_phrase": list(self.exemples_phrase)
        }
