from datetime import datetime, timedelta
from domain.revision_mot import RevisionMot
from database.query_modules.requetes_mots import obtenir_mot_complet

def obtenir_nombre_mot_revise(connexion, id_utilisateur):
        """
        Retourne le nombre de mot revisé par un utilisateur
        """
        requete = ("""
            SELECT COUNT(id_utilisateur)
            from revision_mots
            where id_utilisateur = %s;
        """)
        curseur = connexion.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        donnee = curseur.fetchone()
        return donnee[0]

def ajouter_mot_pour_revision(connexion, id_utilisateur, revision_mot):

    requete = ("""
        INSERT INTO revision_mots VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (id_utilisateur, mot_francais, type_mot)
        DO NOTHING
    """)

    date_prochaine_revision = datetime.now() + timedelta(days=revision_mot.intervalle_revision)
    timestamp_prochaine_revision = date_prochaine_revision.strftime('%Y-%m-%d %H:%M:%S')
    curseur = connexion.cursor()
    curseur.execute(
        requete, 
        (id_utilisateur, revision_mot.obj_mot.mot, 
        revision_mot.obj_mot.type_mot, revision_mot.facteur_aisance,
        revision_mot.intervalle_revision, timestamp_prochaine_revision)
    )
    
    connexion.commit()

def mettre_a_jour_mot_revision(connexion, id_utilisateur, prochaine_revision):
    requete = ("""
        UPDATE revision_mots
        SET facteur_aisance = %s,
            intervalle_revision = %s,
            date_prochaine_revision = %s
        WHERE id_utilisateur = %s and mot_francais = %s 
            and type_mot = %s and 
            LOCALTIMESTAMP > date_prochaine_revision;
    """)

    date_prochaine_revision = datetime.now() + timedelta(days=prochaine_revision.intervalle_revision)
    timestamp_prochaine_revision = date_prochaine_revision.strftime('%Y-%m-%d %H:%M:%S')

    curseur = connexion.cursor()
    curseur.execute(requete, ( 
        prochaine_revision.facteur_aisance,
        prochaine_revision.intervalle_revision,
        timestamp_prochaine_revision,
        id_utilisateur,
        prochaine_revision.obj_mot.mot,
        prochaine_revision.obj_mot.type_mot
    ))
    connexion.commit()


def existe_pret_a_reviser(connexion, id_utilisateur):
    requete = ("""
        SELECT EXISTS (
            SELECT mot_francais, type_mot, facteur_aisance, intervalle_revision FROM revision_mots 
            WHERE id_utilisateur = %s and LOCALTIMESTAMP > date_prochaine_revision
        );
    """)
    curseur = connexion.cursor()
    curseur.execute(requete, (id_utilisateur, ))
    resultat = (curseur.fetchone())[0] 
    return resultat

def obtenir_mots_a_reviser(connexion, id_utilisateur):
    requete = ("""
        SELECT mot_francais, type_mot, facteur_aisance, intervalle_revision FROM revision_mots 
        WHERE id_utilisateur = %s and LOCALTIMESTAMP > date_prochaine_revision
    """)
    curseur = connexion.cursor()
    curseur.execute(requete, (id_utilisateur, ))
    donnees = curseur.fetchall()
    mots_revision = []
    for (mot_fr, type_mot, facteur_aisance, intervalle_revision) in donnees:
        obj_mot = obtenir_mot_complet(connexion, mot_fr, type_mot)
        mots_revision.append(RevisionMot(obj_mot, facteur_aisance, intervalle_revision))
    return mots_revision 

def reinitialiser_apprentissage(connexion, id_utilisateur):
    requete = (
        """
        DELETE FROM revision_mots
        WHERE id_utilisateur = %s
        """
    )
    try:
        curseur = connexion.cursor()
        curseur.execute(requete, (id_utilisateur, ))
        connexion.commit()
        return True

    except Exception as e:
        print(e)
        connexion.rollback()
        return False