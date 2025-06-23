;(function(){
    document.addEventListener('DOMContentLoaded', async () => {

        const WORDS = await fetch('/static/test/fake_bd.json')
            .then(res => res.json())
            .catch(err => {
                console.error('Failed to load word list:', err);
                return [];
            });


        document.querySelectorAll('.search-wrapper').forEach(wrapper => {
            const input = wrapper.querySelector('input');
            const list  = wrapper.querySelector('.suggestions');
            if (!input || !list) return;

            // On Enter →  search
            input.addEventListener('keydown', e => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    const q = input.value.trim();
                    if (!q) return;
                    window.location.href = `/research?q=${encodeURIComponent(q)}`;
                }
            });


            input.addEventListener('input', () => {
                const q = input.value.trim().toLowerCase();
                list.innerHTML = '';
                if (!q) return;

                WORDS
                    .filter(item => item.mot.toLowerCase().startsWith(q))
                    .slice(0, 10)
                    .forEach(item => {
                        const li = document.createElement('li');
                        li.innerHTML = `
              <span class="suggestion-word">${item.mot}</span>
              <span class="suggestion-type">${item.type_mot}</span>
            `;

                        li.addEventListener('click', () => {
                            window.location.href =
                                `/word_definition?word=${encodeURIComponent(item.mot)}`;
                        });
                        list.appendChild(li);
                    });
            });

            document.addEventListener('click', e => {
                if (!wrapper.contains(e.target)) {
                    list.innerHTML = '';
                }
            });
        });
    });
})();
