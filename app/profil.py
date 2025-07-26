class Profil:
    def __init__(self, nom, prenom, pays, chemin_photo, bio):
        self.nom = nom
        self.prenom = prenom
        self.pays = pays
        self.chemin_photo = chemin_photo
        self.biographie = bio

    def __eq__(self, autre):
        return (isinstance(autre, Profil)
                and (
                self.nom == autre.nom
                and self.prenom == autre.prenom
                and self.pays == autre.pays
                and self.chemin_photo == autre.chemin_photo
                and self.biographie == autre.biographie
                ))

    def __str__(self):
        return f'{self.nom}, {self.prenom}\n{self.pays}\n{self.biographie}'
