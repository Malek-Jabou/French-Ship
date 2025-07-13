class ExerciceFrancais:
    def __init__(self, phrase, choix, reponses):
        """
        Phrase -> String
        Choix -> Liste de Liste de String [[a, as, est, ...],
         [mange, manges, ...], ...]
         Reponses -> Liste de Liste de str "Comme ca on peur garder 
         plusieurs bonne réponse selon notre type d'exercice"
        """
        self.phrase = phrase
        self.choix = choix
        self.reponses = reponses

    def __eq__(self, autre):
        return (isinstance(autre, ExerciceFrancais)
                and (self.phrase == autre.phrase 
                and self.choix == autre.choix)
                and self. reponses == autre.reponses)

    def __str__(self):
        return f'{self.phrase}'
