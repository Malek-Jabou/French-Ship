function validerChoixListe() {
    let valide = true;
    const checkboxes = document.querySelectorAll('input[name="id_listes"]:checked');
    console.log(checkboxes.length);
    const messageErreur = document.getElementById("erreur-checkbox");
    messageErreur.innerHTML = "";
    if (checkboxes.length === 0) {
        valide = false;
        const message = document.createElement("p");
        message.textContent = "You need to choose at least one list to insert the word"
        messageErreur.appendChild(message);
    }
    console.log("valide = ", valide);
    return valide;
}