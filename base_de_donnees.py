import psycopg2


class BaseDeDonnees:
    def __init__(self):
        self.connection = None

    def obtenir_connection(self):
        if self.connection is None:
            self.connection = psycopg2.connect(
                                                database="Test_french_ship",
                                                user="Nicolas",
                                                password="Nicolas",
                                                host="127.0.0.1",
                                                port=5432
                                              )
        return self.connection

    def deconnecter(self):
        if self.connection is not None:
            self.connection.close()
