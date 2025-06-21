const lignesEssais = document.querySelectorAll(".ligne-grille");
initialiserLigneEssai(0, lignesEssais.length)


function initialiserLigneEssai(indice, nbLignesGrille) {
    const boitesEntreesLigne = Array.from(lignesEssais[indice].querySelectorAll(".colonne-ligne"));
    
    for (let i = 0; i < boitesEntreesLigne.length; i++) {
        boitesEntreesLigne[i].disabled = false;
        ajouterEntreeLettre(boitesEntreesLigne, boitesEntreesLigne[i], i);
        supprimerEntreeLettre(boitesEntreesLigne, boitesEntreesLigne[i], i);

        verifierSoumissionMot(boitesEntreesLigne, boitesEntreesLigne[i], () => {
            if (indice + 1 < nbLignesGrille) {
                terminerLectureLigneEssai(boitesEntreesLigne);
                initialiserLigneEssai(indice + 1, nbLignesGrille);
            }
        });
    };

    boitesEntreesLigne[0].focus();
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
            const soumissionReussie = await envoyerSoumission(boitesEntreesLigne, soumission);
            
            if (soumissionReussie) {
                initialiserLigneSuivante();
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


function envoyerSoumission(boitesEntreesLigne, soumission) {
    let soumissionBienEnvoyee = fetch("/wordle/submit_try", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ essai: soumission }),
    })
    .then((reponse) => reponse.json())
    .then((resultat_essai) => {
        if (resultat_essai.length > 0) {
            afficherCouleurLettresEssai(boitesEntreesLigne, resultat_essai);
            return true
        } else {
            return false
        }
    })

    return soumissionBienEnvoyee;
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