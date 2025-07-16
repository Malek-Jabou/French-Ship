demarrerApprentissage();

async function demarrerApprentissage() {
    const reponseRevisionMots = await obtenirDonneesRevision();
    let indiceCarte = 0;
    console.log(reponseRevisionMots);

    function remplirCarte(contenuMot) {
        document.getElementById("mot").innerText = contenuMot.mot;
        document.getElementById("type-mot").innerHTML = contenuMot.type_mot;
        document.getElementById("traductions").innerHTML = "<b>Translations: </b>" + convertirTabVersChaine(contenuMot.traductions);

        if (contenuMot.synonymes.length > 0) {
            document.getElementById("synonymes").style.display = "block";
            document.getElementById("synonymes").innerHTML = "<b>Synonyms: </b>" + convertirTabVersChaine(contenuMot.synonymes);
        } else {
            document.getElementById("synonymes").style.display = "none";
        }

        if (contenuMot.antonymes.length > 0) {
            document.getElementById("antonymes").style.display = "block";
            document.getElementById("antonymes").innerHTML = "<b>Antonyms: </b>" + convertirTabVersChaine(contenuMot.antonymes);
        } else {
            document.getElementById("antonymes").style.display = "none";
        }

        if (contenuMot.exemples_phrase.length > 0) {
            document.getElementById("sentence-examples-title").style.display = "block";
            document.getElementById("exemples-phrase").style.display = "block";
            document.getElementById("exemples-phrase").innerHTML = '';
            ajouterExemplesAListe(document.getElementById("exemples-phrase"), contenuMot.exemples_phrase); 
        } else {
            document.getElementById("sentence-examples-title").style.display = "none";
            document.getElementById("exemples-phrase").style.display = "none";
        }
    }

    function changerCarte() {
        indiceCarte++;
        barreProgression.style.width = ((indiceCarte) / reponseRevisionMots.length * 100) + "%";
        barreProgression.innerText = (((indiceCarte) / reponseRevisionMots.length * 100)).toFixed(1) + "%";
        console.log(getComputedStyle(barreProgression).width);
        if (indiceCarte < reponseRevisionMots.length) {
            remplirCarte(reponseRevisionMots[indiceCarte].obj_mot);
            derriereCarte.style.visibility = "hidden";
            derriereCarte.classList.remove("affichage");
        } else {
            document.getElementById("conteneur-espace-droit").style.display = "flex";
            document.getElementById("carte-memoire").classList.add("fin-apprentissage");
            document.getElementById("conteneur-barre-progression").classList.add("fin-apprentissage");
        }
    }

    function initialiserEcoutePasserCarte() {
        document.addEventListener("keydown", (evenement) => {
            const caractere = evenement.key;
            derriereCarte = document.getElementById("derriere-carte");
            barreProgression = document.getElementById("etat-barre");

            if ((caractere === 'ArrowRight' || caractere === ' ') && getComputedStyle(derriereCarte).visibility === 'hidden') {
                derriereCarte.style.visibility = 'visible';
                void derriereCarte.offsetWidth;
                derriereCarte.classList.add("affichage");

            } else if ((caractere === 'ArrowRight' || caractere === ' ') && indiceCarte < reponseRevisionMots.length) {
                changerCarte();
            }
        });
    }

    function initialiserEcouteBoutonsEvaluation() {
        document.getElementById("bouton-oublie").addEventListener("click", () => {
            mettreAJourMotPourRevision(0, reponseRevisionMots[indiceCarte]);
            changerCarte();
        })

        document.getElementById("bouton-difficile").addEventListener("click", () => {
            mettreAJourMotPourRevision(1, reponseRevisionMots[indiceCarte]);
            changerCarte();
        })

        document.getElementById("bouton-moyen").addEventListener("click", () => {
            mettreAJourMotPourRevision(2, reponseRevisionMots[indiceCarte]);
            changerCarte();
        })

        document.getElementById("bouton-facile").addEventListener("click", () => {
            mettreAJourMotPourRevision(3, reponseRevisionMots[indiceCarte]);
            changerCarte();
        })
    }

    if (indiceCarte < reponseRevisionMots.length) {
        remplirCarte(reponseRevisionMots[indiceCarte].obj_mot);
        initialiserEcoutePasserCarte();
        initialiserEcouteBoutonsEvaluation();
    }
}


async function obtenirDonneesRevision() {
    const reponse = await fetch("/learn/review/data");
    return reponse.json()
}

function convertirTabVersChaine(tabChaines) {
    let chaineResultante = "";
    for (let i = 0; i < tabChaines.length; i++) {
        chaineResultante += tabChaines[i] + ", ";
    }
    console.log(chaineResultante);
    return chaineResultante.substring(0, chaineResultante.length - 2);
}

function ajouterExemplesAListe(listeExemples, exemplesPhrase) {
 
    for (let i = 0; i < exemplesPhrase.length; i++) {
        nouveauPoint = document.createElement("li");
        nouveauPoint.innerText = exemplesPhrase[i];
        listeExemples.appendChild(nouveauPoint);
    }
}

async function mettreAJourMotPourRevision(qualite, reponseRevisionMot) {
    const reponseSoumission = await fetch("/learn/review/submit_self_review", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            ...reponseRevisionMot,
            qualite : qualite
        }),
    })

    return reponseSoumission;
}