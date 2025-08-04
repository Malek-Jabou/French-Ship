function verifierChampsAuth() {
    let conteneurChamp = document.getElementsByClassName("entree-container");
    let tousChampsRemplis = true;

    reinitialiserEtatMsgErrChamps(conteneurChamp);

    for (let i = 0; i < conteneurChamp.length; i++) {
        let entreeChamp = conteneurChamp[i].querySelector("input");
        let msgErrChamp = conteneurChamp[i].querySelector("span");
        if (entreeChamp.value === "") {
            tousChampsRemplis = false;
            afficherMsgErrChamp(entreeChamp, msgErrChamp);
        } 
    }

    if (tousChampsRemplis) {
        document.getElementById("form-authentification").submit();
    }
}

function verifierChampsCreerCompte() {
    let conteneurChamp = document.getElementsByClassName("entree-container");
    let tousChampsValides = true;

    // Les regex sont placés en ordre d'apparition des champs pour simplifier l'itération
    // et la validation des champs.
    let regexChamps = [/^[a-zA-Z0-9]{1,50}$/, // nom utilisateur
        /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/, // adresse courriel
        /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,50}$/, // mot de passe
        /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,50}$/, // confirmation mot de passe
        /^[a-zA-Z ,.'-]+$/, // prénom
        /^[a-zA-Z ,.'-]+$/ // nom famille
    ]

    reinitialiserEtatMsgErrChamps(conteneurChamp);

    for (let i = 0; i < conteneurChamp.length; i++) {
        let entreeChamp = conteneurChamp[i].querySelector("input");
        let msgErrChamp = conteneurChamp[i].querySelector("span");
        if (!regexChamps[i].test(entreeChamp.value)) {
            tousChampsValides = false;
            afficherMsgErrChamp(entreeChamp, msgErrChamp);
        } 
    }

    if (tousChampsValides) {
        document.getElementById("form-creer-compte").submit();
    }

}

function reinitialiserEtatMsgErrChamps(conteneurChamp) {
    for (let i = 0; i < conteneurChamp.length; i++) {
        conteneurChamp[i].querySelector("input").style.borderBottom = "1px solid black";
        conteneurChamp[i].querySelector("span").style.display = "none";
    }
}

function afficherMsgErrChamp(champ, msgErr) {
    champ.style.borderBottom = "1px solid red";
    msgErr.style.display = "block";
}