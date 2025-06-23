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

    input.addEventListener('input', async () => {
        const q = input.value.trim().toLowerCase();
        list.innerHTML = '';
        if (!q) return;                     // stop if input is empty

        let matches = [];
        try {
            // example API ? Used gpi for it since i dont know wht it can look like:
            // const res = await fetch(`/api/words?q=${encodeURIComponent(q)}`);
            // if (res.ok) matches = await res.json();

            // temp for tests:
            matches = WORDS.filter(w => w.toLowerCase().startsWith(q));
        } catch (e) {
            console.error(e);
        }

        matches.slice(0,10).forEach(word => {
            const li = document.createElement('li');
            li.textContent = word;
            li.addEventListener('click', () => {
                input.value = word;
                list.innerHTML = '';

            });
            list.appendChild(li);
        });
    });


    document.addEventListener('click', e => {
        if (!input.contains(e.target) && !list.contains(e.target)) {
            list.innerHTML = '';
        }
    });
})();
