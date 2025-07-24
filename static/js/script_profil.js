const boutonResetLearning = document.getElementById('bouton-reset-learning');
const boutonCancelResetLearning = document.getElementById('cancel-reset-learning');

const boutonRemoveAccount = document.getElementById('bouton-remove-account');
const boutonCancelRemoveAccount = document.getElementById('cancel-delete-account');

const boutonSave = document.getElementById('bouton-save');
const boutonBack = document.getElementById('bouton-back');

boutonBack.addEventListener('click', function () {
    window.history.back();
})

boutonRemoveAccount.addEventListener("click", function() {
    document.getElementById("confirm-delete").style.display = "block";
});

boutonCancelRemoveAccount.addEventListener("click", function() {
    document.getElementById("confirm-delete").style.display = "none";
})

boutonResetLearning.addEventListener("click", function() {
    document.getElementById("confirm-reset-lerning").style.display = "block";
});

boutonCancelResetLearning.addEventListener("click", function() {
    document.getElementById("confirm-reset-lerning").style.display = "none";
})