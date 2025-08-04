// FONCTIONS POUR AJOUTER UNE LISTE VIDE

boutonNewList = document.getElementById("button-new-list");
boutonCancelNewList = document.getElementById("cancel-new-list");
boutonConfirmNewList = document.getElementById("confirm-new-list");

boutonNewList.addEventListener("click", function() {
    const messageResultat = document.getElementById("message-resultat-nouvelle-liste");
    messageResultat.innerHTML = "";

    document.getElementById("new-list-pop-up").style.display = 'block';
});

boutonCancelNewList.addEventListener("click", function() {
    document.getElementById("new-list-pop-up").style.display = 'none';
});

boutonConfirmNewList.addEventListener("click", async function() {
    const messageResultat = document.getElementById("message-resultat-nouvelle-liste");
    messageResultat.innerHTML = "";
    
    const nomListe = document.getElementById("list-name").value;

    const reponse = await fetch("/api/list/create_new", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ nom_liste: nomListe.toString() })

    });
    const resultat = await reponse.json();
    const message = document.createElement("p");
    message.textContent = resultat.message
    message.classList.add(resultat.valide ? "message" : "message-erreur");
    
    if (resultat.valide) {
        setTimeout(() => {
            window.location.href = `/list/show_all`;
        }, 1250);
    }

    messageResultat.appendChild(message);
});


// FONCTION POUR AJOUTER UNE LISTE DEPUIS UN FICHIER

boutonImportList = document.getElementById("button-import-list");
boutonCancelImportList = document.getElementById("cancel-import-list");
boutonConfirmImportList = document.getElementById("confirm-import-list");

boutonImportList.addEventListener("click", function() {
    const messageResultat = document.getElementById("message-resultat-import-liste");
    messageResultat.innerHTML = "";
    
    const inputFichier = document.getElementById("fichier");
    inputFichier.value = ""

    document.getElementById("import-list-pop-up").style.display = 'block';
});

boutonCancelImportList.addEventListener("click", function() {
    document.getElementById("import-list-pop-up").style.display = 'none';
});

boutonConfirmImportList.addEventListener("click", async function() {
    const messageResultat = document.getElementById("message-resultat-import-liste");
    messageResultat.innerHTML = "";
    const inputFichier = document.getElementById("fichier");

    if (!inputFichier.files || inputFichier.files.length === 0) {
        messageResultat.innerText = "Please choose a file.";
        return;
    }

    const formData = new FormData();
    formData.append("fichier", inputFichier.files[0]);

    const reponse = await fetch("/api/list/import", {
        method: "POST",
        body: formData

    });
    const resultat = await reponse.json();
    const message = document.createElement("p");
    message.textContent = resultat.message
    message.classList.add(resultat.valide ? "message" : "message-erreur");
    
    if (resultat.valide) {
        setTimeout(() => {
            window.location.href = `/list/show_all`;
        }, 1250);
    }

    messageResultat.appendChild(message);
});