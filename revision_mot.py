

class Revision:
    MIN_INTERVALLE_REVISION = 1

    MIN_FACTEUR_AISANCE = 1.3
    MAX_FACTEUR_AISANCE = 3.0

    MIN_QUALITE_REPONSE = 0
    MAX_QUALITE_REPONSE = 3

    def __init__(self, facteur_aisance = 2.5, intervalle_revision = MIN_INTERVALLE_REVISION):
        self.intervalle_revision = max(0.0, intervalle_revision)
        self.facteur_aisance = max(self.MIN_FACTEUR_AISANCE, min(self.MAX_FACTEUR_AISANCE, facteur_aisance))
        
    def obtenir_nouvelle_intervalle(self, qualite_reponse):
        qualite_assainie = max(self.MIN_QUALITE_REPONSE, min(self.MAX_QUALITE_REPONSE, qualite_reponse))
        nouveau_facteur = self.MIN_FACTEUR_AISANCE
        nouvelle_intervalle = self.MIN_INTERVALLE_REVISION

        if qualite_assainie == self.MIN_QUALITE_REPONSE:
            nouveau_facteur = self.facteur_aisance
            nouvelle_intervalle = self.MIN_INTERVALLE_REVISION
        elif qualite_assainie == 1:
            nouveau_facteur = (
                self.facteur_aisance + (0.1 - (self.MAX_QUALITE_REPONSE - qualite_assainie) * 
                (0.08 + (self.MAX_QUALITE_REPONSE - qualite_assainie) * 0.02))               
            )
            nouvelle_intervalle = max(self.MIN_INTERVALLE_REVISION, self.intervalle_revision * (1 - (1 / nouveau_facteur)))
        else:
            nouveau_facteur = (
                self.facteur_aisance + (0.1 - (self.MAX_QUALITE_REPONSE - qualite_assainie) * 
                (0.08 + (self.MAX_QUALITE_REPONSE - qualite_assainie) * 0.02))               
            )
            nouveau_facteur = max(self.MIN_FACTEUR_AISANCE, min(self.MAX_FACTEUR_AISANCE, nouveau_facteur))
            nouvelle_intervalle = self.intervalle_revision * nouveau_facteur

        nouveau_facteur = round(nouveau_facteur, 2)
        nouvelle_intervalle = round(nouvelle_intervalle, 2)
        return nouveau_facteur, nouvelle_intervalle
        

revision = Revision()

print("2.5 1.0 jours / initial")

nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(3)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / facile")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)


nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(3)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / facile")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)


nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(3)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / facile")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)


nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(1)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / difficile")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)


nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(1)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / difficile")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)

nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(1)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / difficile")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)

nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(1)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / difficile")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)

nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(2)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / moyen")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)

nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(2)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / moyen")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)

nouveau_facteur1, nouvelle_intervalle1 = revision.obtenir_nouvelle_intervalle(0)
print(str(nouveau_facteur1) + " " + str(nouvelle_intervalle1) + " jours / oublié")
revision = Revision(nouveau_facteur1, nouvelle_intervalle1)