;(function(){
    document.addEventListener('DOMContentLoaded', () => {
        document.querySelectorAll('.search-wrapper').forEach(wrapper => {
            const input = wrapper.querySelector('input');
            const list  = wrapper.querySelector('.suggestions');
            if (!input || !list) return;

            let debounceTimer;

            input.addEventListener('keydown', e => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    const q = input.value.trim();
                    if (!q) return;
                    window.location.href = `/research?q=${encodeURIComponent(q)}`;
                }
            });

            input.addEventListener('input', () => {
                clearTimeout(debounceTimer);
                const q = input.value.trim().toLowerCase();
                list.innerHTML = '';
                if (!q) return;

                debounceTimer = setTimeout(() => {
                    fetch(`/api/research/suggest_words?q=${encodeURIComponent(q)}`)
                        .then(res => res.json())
                        .then(data => {
                            data.slice(0, 10).forEach(item => {
                                const li = document.createElement('li');
                                li.innerHTML = `
                  <span class="suggestion-word">${item.mot}</span>
                  <span class="suggestion-type">${item.type_mot}</span>
                `;
                                li.addEventListener('click', () => {
                                    const url = `/research/word_definition?word=${encodeURIComponent(item.mot)}`
                                        + `&type=${encodeURIComponent(item.type_mot)}`;
                                    window.location.href = url;
                                });
                                list.appendChild(li);
                            });
                        })
                        .catch(err => console.error('Error fetching suggestions:', err));
                }, 300);
            });

            document.addEventListener('click', e => {
                if (!wrapper.contains(e.target)) {
                    list.innerHTML = '';
                }
            });
        });
    });
})();

document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.learn-option-box').forEach((el, i) => {
        setTimeout(() => {
            el.classList.add('visible');
        }, 200 * i);
    });
});

document.addEventListener('DOMContentLoaded', () => {
    const select = document.getElementById('page-select');
    if (!select) return;

    select.addEventListener('change', () => {
        const page  = parseInt(select.value, 10);
        const limit = parseInt(select.dataset.limit, 10);
        const params = new URLSearchParams(window.location.search);
        params.set('offset', (page - 1) * limit);
        window.location.search = params.toString();
    });
});
