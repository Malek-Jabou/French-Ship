demarrerPartie();


/**
 * Permet d'initier une partie de mot en folie avec l'app web.
 */
async function demarrerPartie() {
    const lignesEssais = document.querySelectorAll(".ligne-grille");
    const indiceLigneCourante = await recupererEtatPartie(lignesEssais);

    initialiserLigneEssai(indiceLigneCourante, lignesEssais);
}


/**
 * Permet de rejouer une partie de mot en folie avec l'app web.
 */
function rejouerPartie() {
    window.location.replace("/api/game/word_frenzy/reset_game");
}


/**
 * Permet d'afficher l'état actuel de la partie de mot en folie. Est utile
 * lorsqu'un utilisateur quitte la page et revient pour continuer la partie
 * plus tard.
 * 
 * @param {NodeList} lignesEssais l'objet HTML qui contient les lignes de la grille du jeu.
 * @returns                       l'indice de la ligne où l'utilisateur s'était arrêté précédemment.
 */
async function recupererEtatPartie(lignesEssais) {
    const reponseEtatPartie = await fetch("/api/game/word_frenzy/get_state");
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


/**
 * Permet d'initialiser le comportement par défaut de chaque ligne de tentative 
 * pour le jeu mot en folie.
 * 
 * @param {number} indice         l'indice de la ligne à initialiser.
 * @param {NodeList} lignesEssais l'objet HTML qui contient les lignes de la grille.
 */
function initialiserLigneEssai(indice, lignesEssais) {
    if (indice < lignesEssais.length) {
        const boitesEntreesLigne = Array.from(lignesEssais[indice].querySelectorAll(".colonne-ligne"));
    
        for (let i = 0; i < boitesEntreesLigne.length; i++) {
            boitesEntreesLigne[i].disabled = false;
            ajouterEntreeLettre(boitesEntreesLigne, boitesEntreesLigne[i], i);
            supprimerEntreeLettre(boitesEntreesLigne, boitesEntreesLigne[i], i);

            soumettreEssaiMot(boitesEntreesLigne, boitesEntreesLigne[i], () => {
                if (indice + 1 < lignesEssais.length) {
                    terminerLectureLigneEssai(boitesEntreesLigne);
                    initialiserLigneEssai(indice + 1, lignesEssais);
                }
            });
        };

        boitesEntreesLigne[0].focus();
    }
}


/**
 * Permet de terminer la lecture d'une ligne en particulier (désactive tous les inputs
 * de la ligne).
 * 
 * @param {NodeList} boitesEntreesLigne l'objet HTML qui contient les inputs de la ligne.
 */
function terminerLectureLigneEssai(boitesEntreesLigne) {
    for (let i = 0; i < boitesEntreesLigne.length; i++) {
        boitesEntreesLigne[i].disabled = true;
    }
}


/**
 * Ajoute le comportement pour entrer une lettre dans une boîte d'input d'une ligne 
 * comme dans le vrai jeu Wordle.
 * 
 * @param {NodeList} boitesEntreesLigne l'objet HTML qui contient les inputs de la ligne.
 * @param {Node} boiteEntreeLettre      objet HTML qui correspond à l'input où on ajoute la lettre.
 * @param {number} indice               l'indice de la position de la boîte sur la ligne.
 */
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


/**
 * Ajoute le comportement pour supprimer une lettre dans une boîte 
 * d'input d'une ligne comme dans le vrai jeu Wordle.
 * 
 * @param {NodeList} boitesEntreesLigne l'objet HTML qui contient les inputs de la ligne.
 * @param {Node} boiteEntreeLettre      objet HTML qui correspond à l'input où on ajoute la lettre.
 * @param {number} indice               l'indice de la position de la boîte sur la ligne.
 */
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


/**
 * Ajoute le comportement pour soumettre un mot sur une boîte d'une ligne.
 * 
 * @param {NodeList} boitesEntreesLigne l'objet HTML qui contient les inputs de la ligne.
 * @param {Node} boiteEntreeLettre      objet HTML qui correspond à l'input où on ajoute la lettre.
 * @param {Function} initialiserLigneSuivante  fonction qui permet d'initialiser les comportements de la prochaine
 *                                      ligne d'essai.
 */
function soumettreEssaiMot(boitesEntreesLigne, boiteEntreeLettre, initialiserLigneSuivante) {
    boiteEntreeLettre.addEventListener("keydown", async (evenement) => {
        const caractere = evenement.key;
        const essai = boitesEntreesLigne.map(entree => entree.value).join("");

        if (caractere === 'Enter' && validerEssai(essai)) {
            const reponseEnvoiEssai = await envoyerEssai(essai);
            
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


/**
 * Vérifie si un essai est valide.
 * 
 * @param {string} essai l'essai à valider.
 * @returns              true si l'essai est valide, false sinon.
 */
function validerEssai(essai) {
    const soumissionValide = /^[a-z]{5}$/
    return soumissionValide.test(essai)
}


/**
 * Envoie l'essai au serveur au niveau du backend et reçoit la réponse JSON de la part
 * du serveur.
 * 
 * @param {string} essaiEnvoye l'essai à envoyer.
 * @returns         la réponse JSON provenant du serveur par rapport à l'essai envoyé.
 */
async function envoyerEssai(essaiEnvoye) {
    const reponse = await fetch("/api/game/word_frenzy/submit_try", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ essai: essaiEnvoye }),
    })

    return reponse.json();
}


/**
 * Effectue un affichage visuel du message de fin de partie.
 * 
 * @param {number} nbEssais le nombre d'essais tentés par l'utilisateur 
 *                     lorsque la partie s'est terminée.
 * @param {string} solution la solution de la partie jouée par l'utilisateur.
 */
function afficherMsgFinPartie(nbEssais, solution) {
    const conteneurStatistiques = document.getElementById("statistiques");
    conteneurStatistiques.classList.add("affichage");
    document.getElementById("msg-resultat").innerHTML = "<br>Number of words tried: " + nbEssais + "<br><br>Solution: " + solution 
}


/**
 * Permet de retirer l'affichage du message de fin de partie
 */
function fermerMsgFinPartie() {
    document.getElementById("statistiques").style.display = "none";
    document.getElementById("bouton-rejouer").style.visibility = "visible";
}


/**
 * Effectue l'affichage dynamique des couleurs pour un essai.
 * 
 * @param {NodeList} boitesEntreesLigne l'objet HTML qui contient les boîtes contenant 
 *                                      les lettres de l'essai du joueur. 
 * @param {string[]} couleursEssai      tableau de chaines contenant les couleurs écrites en hexadécimal 
 *                                      pour chaque lettre de l'essai.
 */
function afficherCouleurLettresEssai(boitesEntreesLigne, couleursEssai) {
    for (let i = 0; i < boitesEntreesLigne.length; i++) {
        setTimeout(() => {
            boitesEntreesLigne[i].style.backgroundColor = couleursEssai[i];
            boitesEntreesLigne[i].style.border = "2px solid " + couleursEssai[i];
            boitesEntreesLigne[i].style.color = "white";
            boitesEntreesLigne[i].classList.add("rotation");
        }, i * 150);
    }
}


/**
 * Affiche un message d'erreur pour un mot qui est invalide.
 */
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
        }, 5000);
}


/**
 * Permet de récupérer la solution d'une partie terminée de mot en folie
 * en faisant une requête directement au serveur du backend.
 * 
 * @returns l'objet JSON correspondant contenant la solution.
 */
async function recupererSolution() {
    const reponseSolution = await fetch("/api/game/word_frenzy/get_solution");
    return reponseSolution.json();
}