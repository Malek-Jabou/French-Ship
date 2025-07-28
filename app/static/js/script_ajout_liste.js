document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector("form");
    const messageResultat = document.getElementById("message-resultat");

    /**
     *  Fonction qui envoit une demande à la base de données
     *  afin de créer une nouvelle liste à l'utilisateur
     */
    form.addEventListener("submit", async (event) => {
        event.preventDefault(); // Empêche la soumission normale

        const nomListe = document.getElementById("name").value;

        messageResultat.innerHTML = "";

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
});

