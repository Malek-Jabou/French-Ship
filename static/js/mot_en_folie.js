demarrerPartie();

async function demarrerPartie() {
    const lignesEssais = document.querySelectorAll(".ligne-grille");
    const indiceLigneCourante = await recupererEtatPartie(lignesEssais);

    initialiserLigneEssai(indiceLigneCourante, lignesEssais);
}


function rejouerPartie() {
    window.location.replace("/wordle/reset_game");
}


async function recupererEtatPartie(lignesEssais) {

    const reponseEtatPartie = await fetch("/wordle/state");
    const etatPartie = await reponseEtatPartie.json();

    let i = 0;

    if (etatPartie.essais && etatPartie.couleurs_essais) {

        for (; i < etatPartie.essais.length; i++) {
            let boitesEntreesLigne = Array.from(lignesEssais[i].querySelectorAll(".colonne-ligne"));
            for (let j = 0; j < etatPartie.essais[i].length; j++) {
                boitesEntreesLigne[j].value = etatPartie.essais[i][j];
            }
            afficherCouleurLettresEssai(boitesEntreesLigne, etatPartie.couleurs_essais[i]);
        }

        if (etatPartie.termine) {
            donneesSolution = await recupererSolution();
            afficherMsgFinPartie(etatPartie.essais.length, donneesSolution.solution);
            i = lignesEssais.length;
        }
    }

    return i;
}


function initialiserLigneEssai(indice, lignesEssais) {
    if (indice < lignesEssais.length) {
        const boitesEntreesLigne = Array.from(lignesEssais[indice].querySelectorAll(".colonne-ligne"));
    
        for (let i = 0; i < boitesEntreesLigne.length; i++) {
            boitesEntreesLigne[i].disabled = false;
            ajouterEntreeLettre(boitesEntreesLigne, boitesEntreesLigne[i], i);
            supprimerEntreeLettre(boitesEntreesLigne, boitesEntreesLigne[i], i);

            verifierSoumissionMot(boitesEntreesLigne, boitesEntreesLigne[i], () => {
                if (indice + 1 < lignesEssais.length) {
                    terminerLectureLigneEssai(boitesEntreesLigne);
                    initialiserLigneEssai(indice + 1, lignesEssais);
                }
            });
        };

        boitesEntreesLigne[0].focus();
    }
}


function terminerLectureLigneEssai(boitesEntreesLigne) {
    for (let i = 0; i < boitesEntreesLigne.length; i++) {
        boitesEntreesLigne[i].disabled = true;
    }
}


function ajouterEntreeLettre(boitesEntreesLigne, boiteEntreeLettre, indice) {
    boiteEntreeLettre.addEventListener("input", (evenement) => {
        const entree = evenement.target.value;
        const car_valide_re = /^[a-z]*$/;

        if (!car_valide_re.test(entree)) {
            evenement.target.value = "";
        } else if (entree.length > 1 && indice < boitesEntreesLigne.length - 1) {
            boitesEntreesLigne[indice].value = entree[0];
            boitesEntreesLigne[indice + 1].value = entree[1];
            boitesEntreesLigne[indice + 1].focus();
        } else if (entree.length > 1) {
            boitesEntreesLigne[indice].value = entree[0];
        }
    });
}


function supprimerEntreeLettre(boitesEntreesLigne, boiteEntreeLettre, indice) {
    boiteEntreeLettre.addEventListener("keydown", (evenement) => {
        const caractere = evenement.key;
        
        if (caractere === 'Backspace' && indice > 0) {
            evenement.preventDefault();
            evenement.target.value = "";
            boitesEntreesLigne[indice - 1].focus();
        }
    });
}


function verifierSoumissionMot(boitesEntreesLigne, boiteEntreeLettre, initialiserLigneSuivante) {
    boiteEntreeLettre.addEventListener("keydown", async (evenement) => {
        const caractere = evenement.key;
        const soumission = boitesEntreesLigne.map(entree => entree.value).join("");

        if (caractere === 'Enter' && validerSoumission(soumission)) {
            const reponseEnvoiEssai = await envoyerSoumission(boitesEntreesLigne, soumission);
            
            if (reponseEnvoiEssai.couleurs_lettres) {
                afficherCouleurLettresEssai(boitesEntreesLigne, reponseEnvoiEssai.couleurs_lettres);

                if (reponseEnvoiEssai.termine) {
                    donneesSolution = await recupererSolution();
                    afficherMsgFinPartie(reponseEnvoiEssai.nb_essais, donneesSolution.solution);
                } else {
                    initialiserLigneSuivante();
                }

            } else {
                afficherAnimMsgErrMotInvalide();
            }
    
        } else if (caractere === 'Enter') {
            afficherAnimMsgErrMotInvalide();
        }
    });
}


function validerSoumission(soumission) {
    const soumissionValide = /^[a-z]{5}$/
    return soumissionValide.test(soumission)
}


async function envoyerSoumission(boitesEntreesLigne, soumission) {
    const reponse = await fetch("/wordle/submit_try", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ essai: soumission }),
    })

    return reponse.json();
}


function afficherMsgFinPartie(nbEssais, solution) {
    document.getElementById("statistiques").style.visibility = "visible";
    document.getElementById("msg-resultat").innerHTML = "<br>Number of tries: " + nbEssais + "<br>Solution: " + solution 
}


function afficherCouleurLettresEssai(boitesEntreesLigne, resultat_essai) {
    for (let i = 0; i < boitesEntreesLigne.length; i++) {
        setTimeout(() => {
            boitesEntreesLigne[i].style.backgroundColor = resultat_essai[i];
            boitesEntreesLigne[i].style.border = "2px solid " + resultat_essai[i];
            boitesEntreesLigne[i].style.color = "white";
            boitesEntreesLigne[i].classList.add("rotation");
        }, i * 150);
    }
}


function afficherAnimMsgErrMotInvalide() {
    let msgErr = document.getElementById('msg-err-mot-invalide');
        msgErr.classList.remove("retrait");
        msgErr.style.visibility = "visible";
        void msgErr.offsetWidth;
        msgErr.classList.add("affichage");

        setTimeout(() => {
            msgErr.classList.remove("affichage");
            msgErr.classList.add("retrait");
            setTimeout(() => {
                msgErr.style.visibility = "hidden";
            }, 600);
        }, 2500);
}


async function recupererSolution() {
    const reponseSolution = await fetch("/wordle/get_solution");
    return reponseSolution.json();
}