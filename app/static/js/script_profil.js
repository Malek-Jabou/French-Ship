const boutonResetLearning = document.getElementById('bouton-reset-learning');
const boutonCancelResetLearning = document.getElementById('cancel-reset-learning');
const boutonConfirmResetLearning = document.getElementById('reset-learning');

const boutonRemoveAccount = document.getElementById('bouton-remove-account');
const boutonCancelRemoveAccount = document.getElementById('cancel-delete-account');
const boutonConfirmRemoveAccount = document.getElementById('delete-account');

const boutonSave = document.getElementById('bouton-save');
const boutonBack = document.getElementById('bouton-back');


// fonction pour le retour à la page précédante
boutonBack.addEventListener('click', function () {
    window.location.href = "/profile";
})

/**
 * Affiche la fenêtre de confirmation de suprression de compte
 */
boutonRemoveAccount.addEventListener("click", function() {
    document.getElementById("confirm-delete").style.display = "block";
});

/**
 * Retire la fenêtre de confirmation de suprression de compte
 */
boutonCancelRemoveAccount.addEventListener("click", function() {
    document.getElementById("confirm-delete").style.display = "none";
})

/**
 * Affiche la fenêtre de confirmation de réinitialisation de la liste de mots vus
 */
boutonResetLearning.addEventListener("click", function() {
    document.getElementById("confirm-reset-lerning").style.display = "block";
});

/**
 * Retire la fenêtre de confirmation de réinitialisation de la liste de mots vus
 */
boutonCancelResetLearning.addEventListener("click", function() {
    document.getElementById("confirm-reset-lerning").style.display = "none";
})

/**
 * Effectue la demande au backend pour la sauvegarde
 */
boutonSave.addEventListener("click", async function () {
    const nom = document.getElementById('champs-nom').value;
    const prenom = document.getElementById('champs-prenom').value;
    const pays = document.getElementById('champs-pays').value;
    const biographie = document.getElementById('champs-biographie').value;
    const responseSauvegarde = await fetch("/api/profile/modify_personal_data", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            nom: nom,
            prenom: prenom,
            pays: pays,
            biographie: biographie
        })
    });
    const resultat = await responseSauvegarde.json();
    const messageResultat = document.getElementById("resultat-save");
    messageResultat.innerHTML = "";
    const message = document.createElement("p");
    message.textContent = resultat.message
    message.classList.add(resultat.valide ? "resultat-valide" : "resultat-invalide");
    messageResultat.appendChild(message);
})

/**
 * Effectue la demande au backend pour réinitialiser la progression de l'apprentissage dans la liste de mots vus
 */
boutonConfirmResetLearning.addEventListener("click", async function() {
    const responseReset = await fetch("/api/profile/reset_learning_data", {
        method: "POST"
    });
    document.getElementById("confirm-reset-lerning").style.display = "none";
    const resultat = await responseReset.json();
    const messageResultat = document.getElementById("resultat-advanced-settings");
    messageResultat.innerHTML = "";
    const message = document.createElement("p");
    message.textContent = resultat.message
    message.classList.add(resultat.valide ? "resultat-valide" : "resultat-invalide");
    messageResultat.appendChild(message);
})

/**
 * Effectue la demande au backend pour retirer un compte utilisateur
 */
boutonConfirmRemoveAccount.addEventListener("click", async function() {
    const responseDelete = await fetch("/api/profile/delete_account", {
        method: "POST"
    });
    document.getElementById("confirm-delete").style.display = "none";
    const resultat = await responseDelete.json();
    const messageResultat = document.getElementById("resultat-advanced-settings");
    messageResultat.innerHTML = "";
    const message = document.createElement("p");
    message.textContent = resultat.message
    message.classList.add(resultat.valide ? "resultat-valide" : "resultat-invalide");
    messageResultat.appendChild(message);

    if (resultat.valide) {
        setTimeout(() => {
            window.location.href = "/";
        }, 1250);
    }
})