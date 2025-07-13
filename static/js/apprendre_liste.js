async function demarrerApprentissage(idListe) {
    const reponseMots = await obtenirDonneesListe(idListe);
    let indiceCarte = 0;
    console.log(reponseMots);

    function remplirCarte(contenuMot) {
        document.getElementById("mot").innerText = contenuMot.mot;
        document.getElementById("type-mot").innerHTML = "<b>Type: </b>" + contenuMot.type_mot;
        document.getElementById("traductions").innerHTML = "<b>Translations: </b>" + convertirTabVersChaine(contenuMot.traductions);

        if (contenuMot.synonymes.length > 0) {
            document.getElementById("synonymes").innerHTML = "<b>Synonyms: </b>" + convertirTabVersChaine(contenuMot.synonymes);
        }

        if (contenuMot.antonymes.length > 0) {
            document.getElementById("antonymes").innerHTML = "<b>Antonyms: </b>" + convertirTabVersChaine(contenuMot.antonymes);
        }
    }

    function initialiserEcoutePasserCarte() {
        document.addEventListener("keydown", (evenement) => {
            const caractere = evenement.key;
            derriereCarte = document.getElementById("derriere-carte");
            barreProgression = document.getElementById("etat-barre");

            if ((caractere === 'ArrowRight' || caractere === ' ') && getComputedStyle(derriereCarte).display === 'none') {
                derriereCarte.style.display = 'flex';

            } else if ((caractere === 'ArrowRight' || caractere === ' ') && indiceCarte < reponseMots.length) {
                ajouterMotPourRevision(reponseMots[indiceCarte]);
                indiceCarte++;
                barreProgression.style.width = ((indiceCarte) / reponseMots.length * 100) + "%";
                barreProgression.innerText = (((indiceCarte) / reponseMots.length * 100)).toFixed(1) + "%";
                console.log(getComputedStyle(barreProgression).width);
                if (indiceCarte < reponseMots.length) {
                    remplirCarte(reponseMots[indiceCarte]);
                    derriereCarte.style.display = "none";
                }
            }
        });
    }

    if (indiceCarte < reponseMots.length) {
        remplirCarte(reponseMots[indiceCarte]);
        initialiserEcoutePasserCarte();
    }
}

async function obtenirDonneesListe(idListe) {
    const reponse = await fetch("/list/" + idListe + "/data");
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

async function ajouterMotPourRevision(reponseMot) {
    const reponseSoumission = await fetch("/list/learn/submit_new_word_learned", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(reponseMot),
    })

    return reponseSoumission;
}