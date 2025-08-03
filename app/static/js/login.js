function verifierChamps() {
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