let timeLeft = 20;
let timerInterval = null;
let collectedWords = [];

const mots = document.getElementById('mots');
const demarrer = document.getElementById('demarrer');
const resultatEl = document.getElementById('resultat');
const timerEl = document.getElementById('timer');
const lettres_aleatoire = document.getElementById('lettre_aleatoire')

demarrer.addEventListener('click', function () {
    if (timerInterval !== null) {
        clearInterval(timerInterval);
    }
    
    afficherLettres();
    timeLeft = 300;
    timerEl.textContent = `${timeLeft}`;
    mots.disabled = false;
    mots.focus();
    collectedWords = [];
    resultatEl.textContent = '';
    mots.value = '';

    timerInterval = setInterval(() => {
        timeLeft--;
        timerEl.textContent = `${timeLeft}`;
        if (timeLeft <= 0) {
            clearInterval(timerInterval);
            mots.disabled = true;
            submit_words(collectedWords);  
        }
    }, 1000);
});



mots.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        const word = mots.value.trim();
        if (word.length > 0) {
            collectedWords.push(word);
            mots.value = '';
        }
    }
});


function submit_words(mots) {
    fetch('/api/game/five_letter_rush/submit_words', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            words: mots,
            letters: lettres_imposees
        })
    })
    .then(res => res.json())
    .then(data => {
        resultatEl.innerHTML = `${data.message}<br>Valid words: ${data.valid_words.join(', ')}`;
    });
}


function afficherLettres() {
    fetch('/api/game/five_letter_rush/get_letters')
        .then(response => response.json())
        .then(data => {
            lettres_imposees = data.letters; 
            const lettresDiv = document.getElementById('lettres-imposees');
            lettresDiv.innerHTML = data.letters.map(l => `<span class="lettre">${l.toUpperCase()}</span>`).join(' ');
        });
}
