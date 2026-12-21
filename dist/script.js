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

for (const button of document.querySelectorAll('.read')) {
  const dialog = document.getElementById(button.getAttribute('aria-controls'));
  button.addEventListener('click', () => {
    dialog.showModal();
    dialog.scrollTop = 0;
  });
  dialog.querySelector('.close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
}

function setMode(mode) {
  for (const button of document.querySelectorAll('[data-mode]')) {
    const active = button.dataset.mode === mode;
    button.setAttribute('aria-pressed', String(active));
    document.getElementById(button.dataset.mode).hidden = !active;
  }
}
for (const button of document.querySelectorAll('[data-mode]')) {
  button.addEventListener('click', () => setMode(button.dataset.mode));
}
function followEvaluationLink() {
  if (location.hash === '#evaluation') {
    setMode('evaluation');
    document.getElementById('leadership').scrollIntoView();
  }
}
window.addEventListener('hashchange', followEvaluationLink);
followEvaluationLink();
for (const method of document.querySelectorAll('.method')) {
  const buttons = method.querySelectorAll('[data-step]');
  const panels = method.querySelectorAll('.explanation > div');
  buttons.forEach((button, index) => {
    button.addEventListener('click', () => {
      buttons.forEach((item, i) => {
        item.setAttribute('aria-pressed', String(index === i));
        panels[i].hidden = index !== i;
      });
    });
  });
}

// Decorative line studies use a fixed coordinate system at any pixel density.
function draw(canvas) {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (!width || !height) return;
  const scale = Math.min(window.devicePixelRatio, 2);
  canvas.width = width * scale;
  canvas.height = height * scale;
  const ctx = canvas.getContext('2d');
  const hero = canvas.id === 'wave';
  const type = Number(canvas.dataset.art);
  ctx.scale(canvas.width / 900, canvas.height / (hero ? 620 : 340));
  if (hero) {
    const fade = ctx.createLinearGradient(0, 0, 900, 0);
    fade.addColorStop(0, 'rgba(62,108,220,0)');
    fade.addColorStop(.22, 'rgba(62,108,220,.32)');
    fade.addColorStop(.9, 'rgba(62,108,220,.52)');
    fade.addColorStop(1, 'rgba(62,108,220,0)');
    ctx.strokeStyle = fade;
    ctx.lineWidth = .85;
    for (let i = 0; i < 44; i++) {
      ctx.beginPath();
      ctx.moveTo(0, 410 + i * 2.2);
      ctx.bezierCurveTo(215, 420 - i * 7, 260, 635 - i * 4, 490, 300 + i * 3);
      ctx.bezierCurveTo(650, 90 + i * 7, 705, 60 + i * 2, 900, 225 + i * 5);
      ctx.stroke();
    }
    return;
  }
  const palettes = [['#e1ebff','#2754cc'],['#e2f3f1','#0a7876'],['#eee9ff','#6d49c5'],['#fce6f2','#b72576']];
  const [paper, ink] = palettes[type];
  ctx.fillStyle = paper;
  ctx.fillRect(0, 0, 900, 340);
  ctx.strokeStyle = ink;
  ctx.lineWidth = 1.7;
  ctx.translate(695, 171);
  for (let i = 0; i < 42; i++) {
    ctx.beginPath();
    if (type === 0) {
      ctx.moveTo(-315, i * 2 - 42);
      ctx.bezierCurveTo(-130, -460 + i * 14, -110, 430 - i * 9, 60, 46 - i * 3);
      ctx.bezierCurveTo(155, -182 + i * 2, 220, 220 - i * 9, 340, 0);
    } else if (type === 1) {
      ctx.moveTo(-212, i * 5 - 103);
      ctx.lineTo(0, i * 5 - 204);
      ctx.lineTo(212, i * 5 - 103);
      ctx.lineTo(0, i * 5 - 2);
      ctx.closePath();
    } else if (type === 2) {
      ctx.rotate(Math.PI / 42);
      ctx.ellipse(0, 0, 209, 86, 0, 0, Math.PI * 2);
    } else {
      ctx.save();
      ctx.rotate(i * .021);
      ctx.roundRect(-180 + i * 4, -180 + i * 4, 360 - i * 8, 360 - i * 8, 24);
      ctx.restore();
    }
    ctx.stroke();
  }
}
const resizeArt = new ResizeObserver(entries => {
  for (const entry of entries) draw(entry.target);
});
document.querySelectorAll('canvas').forEach(canvas => resizeArt.observe(canvas));
