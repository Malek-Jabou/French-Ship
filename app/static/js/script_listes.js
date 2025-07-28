document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('list-filter');
    if (!input) return;

    input.addEventListener('input', () => {
        const q = input.value.toLowerCase();
        document.querySelectorAll('.list-card').forEach(card => {
            const title = card.dataset.title || '';
            card.style.display = title.includes(q) ? '' : 'none';
        });
    });
});



document.addEventListener('DOMContentLoaded', () => {
    const input    = document.getElementById('list-filter');
    const clearBtn = document.querySelector('.search-clear');
    const wrapper  = document.querySelector('.lists-searchbar');

    // dropdown
    const sugg = document.createElement('ul');
    sugg.className = 'suggestions';
    wrapper.appendChild(sugg);

    // search bar filtre pour 10 listes
    input.addEventListener('input', () => {
        const q = input.value.trim().toLowerCase();
        sugg.innerHTML = '';
        if (!q) return;

        LISTS
            .filter(item => item.title.toLowerCase().includes(q))
            .slice(0, 10)
            .forEach(item => {
                const li = document.createElement('li');
                li.textContent = item.title;
                li.addEventListener('click', () => {
                    window.location.href = `/api/list/${item.id}`;
                });
                sugg.appendChild(li);
            });
    });

    // enleve les suggestions
    document.addEventListener('click', e => {
        if (!wrapper.contains(e.target)) {
            sugg.innerHTML = '';
        }
    });

    // enleve input et suggestion
    clearBtn.addEventListener('click', () => {
        input.value = '';
        sugg.innerHTML = '';
        input.focus();
    });
});

