from mot import Mot


class ListeMot:

    def __init__(self, id, title, mots):
        self.id = id
        self.title = title
        self.mots = mots

    def __eq__(self, autre):
        return (isinstance(autre, ListeMot)
                and (self.title == autre.title and self.mots == autre.mots))

    def __str__(self):
        str_mots = ', '.join(mot.mot for mot in self.mots)
        return f'{self.title}:\n{str_mots}'
