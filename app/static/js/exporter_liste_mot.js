const boutonExport = document.getElementById('button-export');

const boutonCancelExport = document.getElementById('cancel-export-list');
const boutonConfirmExport = document.getElementById('confirm-export-list');

/**
 * Affiche la fenêtre du formulaire de l'export de la liste
 */
boutonExport.addEventListener("click", function() {
    document.getElementById("export-list-pop-up").style.display = "block";
});

/**
 * Retire la fenêtre de formulaire de l'export de la liste
 */
boutonCancelExport.addEventListener("click", function() {
    document.getElementById("export-list-pop-up").style.display = "none";
})

boutonConfirmExport.addEventListener("click", async function() {
    const resultatExport = document.getElementById('resultat-export');
    resultatExport.innerHTML = "";
    const message = document.createElement("p");
    resultatExport.className = "output-export-content"

    const options = [
        document.getElementById("csv"),
        document.getElementById("json"),
        document.getElementById("txt")
    ]
    const formatsChoisi = options.filter(format => format.checked);

    if (formatsChoisi.length != 1) { 
        message.textContent = "Please choose one format";
        resultatExport.appendChild(message);
        return;
    }

    const format = formatsChoisi[0].id;
    if (!["csv", "json", "txt"].includes(format)){ 
        message.textContent = "Only one format at the time";
        resultatExport.appendChild(message);
        return;
    }

    // Obtenir le id de la liste de mot
    const mainElement = document.querySelector('.lists-page');
    const listeId = mainElement.dataset.listeId;

    const responseExport = await fetch("/api/list/export", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            id: listeId,
            format: format
        })
    });

    const resultatServeur = await responseExport.json();
    if (resultatServeur.valide) {
        telechargerFichier(resultatServeur.nomFichier,
         resultatServeur.typeFichier,
         resultatServeur.donnees);
        message.textContent = "File exported!";
    } else {
        message.textContent = resultat.message;
    }
    resultatExport.appendChild(message);

    setTimeout(() => {
        resultatExport.innerHTML = "";
        document.getElementById("export-list-pop-up").style.display = "none";}
        , 3000);
}) 

function telechargerFichier(nomFichier, typeFichier, donnees) {
    // Creer un fichier avec le résultat du serveur
    const a = document.createElement('a');
    const fichier = new Blob([donnees], { type: typeFichier});
    const lien = window.URL.createObjectURL(fichier);

    // rendre le <a> téléchargeable
    a.href = lien;
    a.download = nomFichier;
    a.style.display = "none";
    document.body.append(a);

    a.click();

    // Retirer le URL
    a.remove();
    window.URL.revokeObjectURL(lien);
}