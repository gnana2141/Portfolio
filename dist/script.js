const menu = document.querySelector('#menu');
const nav = document.querySelector('#navigation');
const links = [...nav.querySelectorAll('a')];

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
}

menu.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) setMenu(false);
});

const observer = new IntersectionObserver(entries => {
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    for (const link of links) {
      const active = link.hash === '#' + entry.target.id;
      link.classList.toggle('active', active);
      if (active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
  }
}, {rootMargin: '-15% 0px -60% 0px'});
document.querySelectorAll('section[id]').forEach(section => observer.observe(section));

const search = document.querySelector('#search');
const cards = document.querySelectorAll('#tools article');
const statusLine = document.querySelector('#matches');
function filterTools() {
  const query = search.value.trim().toLowerCase();
  let count = 0;
  for (const card of cards) {
    card.hidden = !card.textContent.toLowerCase().includes(query);
    if (!card.hidden) count++;
    for (const item of card.querySelectorAll('span')) {
      item.classList.toggle('hit', Boolean(query) && item.textContent.toLowerCase().includes(query));
    }
  }
  statusLine.textContent = !query ? '' : count === 0
    ? 'No matching technologies. Try another name or clear the search.'
    : count + (count === 1 ? ' matching group' : ' matching groups');
}
search.addEventListener('input', filterTools);
window.addEventListener('pageshow', filterTools);
