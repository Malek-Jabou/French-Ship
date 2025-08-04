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
