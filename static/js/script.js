;(function(){
    const input = document.querySelector('header.frenchship-header .search-input');
    const list  = document.querySelector('header.frenchship-header .suggestions');

    // TEMPLATE:
    const WORDS = [
        'Apple', 'Apricot', 'Banana', 'Blueberry', 'Cherry',
        'Dictionary', 'Definition', 'Docker', 'Echo', 'French',
        // words starting with “D”
        'Delight', 'Daring', 'Dolphin', 'Dynamic', 'Dazzle',
        'Distant', 'Doctrine', 'Depend', 'Discovery', 'Destiny'
    ];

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
