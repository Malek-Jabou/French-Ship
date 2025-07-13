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

    def ajouter_mot(self, mot):
        from base_de_donnees import BaseDeDonnees
        bd = BaseDeDonnee()
        if (bd.ajouter_mot_liste(mot.mot, mot.type_mot, self.id)):
            self.mots.append(mot)
            return True
        return False

    def retirer_mot(self, mot):
        from base_de_donnees import BaseDeDonnees
        bd = BaseDeDonnee()
        if bd.supprimer_mot_liste(mot.mot, mot.type_mot, self.id):
            self.mots.remove(mot)
            return True
        return False
