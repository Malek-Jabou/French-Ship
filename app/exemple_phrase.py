class ExemplePhrase:

    def __init__(self, id, contenu):
        self.id = id
        self.contenu = contenu

    def __eq__(self, autre):
        return isinstance(autre, ExemplePhrase) and (self.contenu == autre.contenu or self.id == autre.id)
    
    def __hash__(self):
        return hash((self.contenu, self.id))
    
    def __str__(self):
        return f'{self.id} {self.contenu}'
