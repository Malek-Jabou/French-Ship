class ListeMot:

    def __init__(self, id, title, mots):
        self.id = id
        self.title = title
        self.mots = mots

    def __eq__(self, autre):
        return (isinstance(autre, ListeMot)
                and (self.title == autre.title and self.mots == autre.mots))

    def __str__(self):
        str_mots = '\n'.join(f'{mot.mot}, {mot.type_mot}: {mot.traductions}' for mot in self.mots)
        return f'{self.title}:\n{str_mots}'

    def convertir_vers_dictionnaire(self):
        return {
            "id": self.id,
            "title": self.title,
            "mots": [mot.convertir_vers_dictionnaire() for mot in self.mots]
        }
