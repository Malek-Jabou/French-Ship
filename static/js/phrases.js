async function loadQuestions() {
  console.log("This message will appear in the browser's developer console.");      let score = 0;

  const exemples = await fetch("/load_sentences");
  const data = await exemples.json();

  const container = document.getElementById("questions");
  container.innerHTML = "";

  data.forEach(q => {
    const phrase = q.sentence;
    const choices = q.choices;
    const correct = q.correct[0]; 

    const div = document.createElement("div");
    div.classList.add("question");
    div.dataset.answer = correct;

    const select = document.createElement("select");
    select.innerHTML = `<option value="">--choisissez--</option>` +
      choices.map(c => `<option value="${c}">${c}</option>`).join("");

    div.innerHTML = phrase.replace("___", select.outerHTML) +
      '<span class="resultat"></span>';

    container.appendChild(div);
  });
  container.appendChild(ol);
}


window.onload = loadQuestions;

    function checkAnswers() {
      const questions = document.querySelectorAll('.question');
      console.log("This message will appear in the browser's developer console.");      let score = 0;
      questions.forEach(q => {

        const correct = q.dataset.answer;
        const selected = q.querySelector('select').value;
        const result = q.querySelector('.resultat');

        if (selected === "") {
          result.textContent = "Choose an option.";
          result.style.color = "orange";
        } else if (selected === correct) {
          score++;
          result.textContent = "Correct !";
          result.style.color = "green";
        } else {
          result.textContent = "Wrong try again!";
          result.style.color = "red";
        }
      });
    document.getElementById('affichage_score').textContent = `Score : ${score} / ${questions.length}`;
      document.getElementById('verifyBtn').style.display  = 'none';
      document.getElementById('restartBtn').style.display = 'inline-block';
    }