const boutonExport = document.getElementById('button-export');

const boutonCancelExport = document.getElementById('cancel-export-list');
const boutonConfirmExport = document.getElementById('confirm-export-list');

/**
 * Affiche la fenêtre du formulaire de l'export de la liste
 */
boutonExport.addEventListener("click", function() {
    console.log("ok")
    document.getElementById("export-list-pop-up").style.display = "block";
});

/**
 * Retire la fenêtre de formulaire de l'export de la liste
 */
boutonCancelExport.addEventListener("click", function() {
    document.getElementById("export-list-pop-up").style.display = "none";
})
