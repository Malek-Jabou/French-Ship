class Mot:
    # mot | type | traduction | synonymes | antonymes
    def __init__(self, mot, type, traduction, synonymes, antonymes):
        self.mot = mot
        self.type = type
        self.traduction = traduction
        self.synonymes = synonymes
        self.antonymes = antonymes

    def __eq__(self, other):
        if isinstance(other, Person):
            return self.mot == other.mot and self.type == other.type
        return False
