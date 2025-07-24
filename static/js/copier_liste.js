const boutonBack = document.getElementById('bouton-back');

const boutonCopierListe = document.getElementById('copy-button');
const boutonCancelCopierListe = document.getElementById('cancel-copy-list');
const boutonConfirmCopierListe = document.getElementById('confirm-copy-list');


// fonction pour le retour à la page précédante
boutonBack.addEventListener('click', function () {
    history.back();
})

/**
 * Affiche la fenêtre du formulaire de copie de la liste
 */
boutonCopierListe.addEventListener("click", function() {
    document.getElementById("copy-list-pop-up").style.display = "block";
});

/**
 * Retire la fenêtre de formulaire de copie de la liste
 */
boutonCancelCopierListe.addEventListener("click", function() {
    document.getElementById("copy-list-pop-up").style.display = "none";
})

/**
 * Effectue la demande au backend pour copier la liste
 */
boutonConfirmCopierListe.addEventListener("click", async function () {
    const title = document.getElementById('title-new-list').value;
    const id_liste = boutonConfirmCopierListe.dataset.idListe;
    const responseCopie = await fetch("/bd/copier_liste", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            title: title,
            id_liste: id_liste
        })
    });
    const resultat = await responseCopie.json();
    // Retirer l'affichage du premier pop up
    document.getElementById("copy-list-pop-up").style.display = "none";
    //Afficher le second pop up
    document.getElementById("resultat-copie").style.display = "block";
    // Dans le div content du second ajouter un h4
    divMessage = document.getElementById("resultat-copie-content");
    divMessage.innerHTML = "";
    const message = document.createElement("h4");
    // Ajout des classes
    message.classList.add(resultat.valide ? "resultat-valide" : "resultat-invalide");
    message.classList.add("title-pop-up");
    //Ajout du message
    message.textContent = resultat.message

    divMessage.appendChild(message);

    setTimeout(() => {
        document.getElementById("resultat-copie").style.display = "none";}
        , 3000);
})

