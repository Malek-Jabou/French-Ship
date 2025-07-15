

class RevisionMot:
    MIN_INTERVALLE_REVISION = 5 / (24 * 60) # 5 minutes en jours

    MIN_FACTEUR_AISANCE = 1.3
    MAX_FACTEUR_AISANCE = 3.0

    MIN_QUALITE_REPONSE = 0
    MAX_QUALITE_REPONSE = 3

    def __init__(self, obj_mot, facteur_aisance = 2.5, intervalle_revision = MIN_INTERVALLE_REVISION):
        self.obj_mot = obj_mot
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

        return nouveau_facteur, nouvelle_intervalle
    
    def convertir_vers_dictionnaire(self):
        return {
            "obj_mot": self.obj_mot.convertir_vers_dictionnaire(),
            "facteur_aisance": self.facteur_aisance,
            "intervalle_revision": self.intervalle_revision
        }