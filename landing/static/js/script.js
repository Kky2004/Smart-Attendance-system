// Roll-call on the landing hero: names are marked one at a time, once.
// The HTML already holds the finished register, so without JavaScript,
// or with reduced motion, visitors see the final state straight away.
(function () {
    const table = document.querySelector('[data-rollcall]');
    if (!table) return;

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduceMotion) return;

    const rows = Array.from(table.querySelectorAll('tbody tr'));
    const count = document.querySelector('[data-rollcall-count]');
    const firstDelay = 700;
    const step = 650;

    rows.forEach((row) => row.classList.add('is-waiting'));
    if (count) count.textContent = '0';

    let present = 0;
    rows.forEach((row, i) => {
        window.setTimeout(() => {
            rows.forEach((r) => r.classList.remove('is-current'));
            row.classList.remove('is-waiting');
            row.classList.add('is-current');
            if (row.querySelector('.badge--present')) present += 1;
            if (count) count.textContent = String(present);

            if (i === rows.length - 1) {
                window.setTimeout(() => row.classList.remove('is-current'), step);
            }
        }, firstDelay + i * step);
    });
})();
