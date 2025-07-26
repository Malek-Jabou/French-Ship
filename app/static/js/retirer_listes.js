function validerListeARetirer() {
    let valide = true;
    const checkboxes = document.querySelectorAll('input[name="liste-selection"]:checked');
    console.log(checkboxes.length);
    const messageErreur = document.getElementById("erreur-checkbox");
    messageErreur.innerHTML = "";
    if (checkboxes.length === 0) {
        valide = false;
        const message = document.createElement("p");
        message.textContent = "You need to choose at least one list before removing"
        messageErreur.appendChild(message);
    }
    return valide;
}