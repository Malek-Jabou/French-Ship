import re

class CreationCompte:

    def __init__(self, nom_utilisateur, courriel, mot_de_passe, mot_passe_confirmation, prenom_personne, nom_personne):
        self.nom_utilisateur = nom_utilisateur
        self.courriel = courriel
        self.mot_de_passe = mot_de_passe
        self.mot_passe_confirmation = mot_passe_confirmation
        self.prenom_personne = prenom_personne
        self.nom_personne = nom_personne

    def verifier_champs_presents(self):
        return (self.nom_utilisateur and self.courriel and 
                self.mot_de_passe and self.mot_passe_confirmation and
                self.prenom_personne and self.nom_personne)
    
    def verifier_champs_valides(self):
        return (not re.search("^[a-zA-Z0-9]{1,50}$", self.nom_utilisateur) or
                not re.search("^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$", self.courriel) or
                not re.search("^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d).{8,50}$/", self.mot_de_passe) or
                self.mot_de_passe != self.mot_passe_confirmation or
                not re.search("^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d).{8,50}$", self.prenom_personne) or
                not re.search("^[a-zA-Z ,.'-]+$", self.nom_personne))
        