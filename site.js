const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const nav = $('#nav');
const toggle = $('.toggle');

function menu(open) {
  nav.classList.toggle('open', open);
  toggle.setAttribute('aria-expanded', String(open));
  toggle.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
}
toggle.onclick = () => menu(!nav.classList.contains('open'));
document.addEventListener('click', event => {
  if (!toggle.contains(event.target)) menu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    menu(false);
    toggle.focus();
  }
});
const toc = $('.policy details');
if (toc && matchMedia('(max-width: 880px)').matches) toc.open = false;
if (location.pathname === '/') {
  if (location.hash === '#games') location.replace('/games/#games');
  if (['#screens','#game','#join'].includes(location.hash)) {
    location.replace('/games/dice-of-abyss/' + location.hash);
  }
}

for (const trigger of all('[data-open]')) {
  trigger.onclick = event => {
    event.preventDefault();
    const modal = document.getElementById(trigger.dataset.open);
    modal.showModal();
    modal.querySelector('video')?.play().catch(() => {});
  };
}
for (const movie of all('dialog video')) {
  movie.closest('dialog').onclose = () => {
    movie.pause();
    movie.currentTime = 0;
  };
}
for (const modal of all('dialog')) {
  modal.querySelector('.close').onclick = () => modal.close();
  modal.onclick = event => {
    if (event.target !== modal) return;
    const bounds = modal.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) modal.close();
  };
}

const rail = $('.rail');
if (rail) {
  const images = all('.rail img');
  const viewer = $('#viewer');
  let current = 0;
  function view(index) {
    current = (images.length + index) % images.length;
    const source = images[current];
    $('#viewer img').src = source.src;
    $('#viewer img').alt = source.alt;
    $('#viewer span').textContent = (current+1) + ' / ' + images.length + ' · ' + source.alt;
    if (!viewer.open) viewer.showModal();
  }
  images.forEach((img,index) => {
    img.parentElement.onclick = event => {event.preventDefault(); view(index);};
  });
  $('#viewer .next').onclick = () => view(current+1);
  $('#viewer .prev').onclick = () => view(current-1);
  viewer.onkeydown = event => {
    if (event.key === 'ArrowRight') view(current+1);
    if (event.key === 'ArrowLeft') view(current-1);
  };
  const step = () => rail.children[1].offsetLeft - rail.children[0].offsetLeft;
  function railStatus() {
    const i = Math.round(rail.scrollLeft / step());
    const visible = Math.round(rail.clientWidth / step());
    const range = visible === 1 ? i + 1 : (i + 1) + '–' + Math.min(i + visible, images.length);
    $('#position').textContent = range + ' / ' + images.length;
    $('#screens .prev').disabled = rail.scrollLeft <= 1;
    $('#screens .next').disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 1;
  }
  function moveBy(direction) {
    const width = step();
    rail.scrollBy({left:direction * Math.round(rail.clientWidth / width) * width,
      behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
  }
  $('#screens .next').onclick = () => moveBy(1);
  $('#screens .prev').onclick = () => moveBy(-1);
  rail.onscroll = railStatus;
  new ResizeObserver(railStatus).observe(rail);
  railStatus();
}

const embers = $('.embers');
for (let i = 0; embers && i < 82; i++) {
  const spark = document.createElement('i');
  spark.style.cssText = 'left:' + (i * 43.67 % 100) + '%;top:' + (i * i * 11.11 + 7*i % 17) % 100 +
    '%;--size:' + (i % 3 === 0 ? 2 : 1) + 'px;animation-delay:-' + i%10 + 's';
  embers.append(spark);
}

// Keep participation links from the news board and older bookmarks useful.
if (location.hash === '#join') document.querySelector('dialog#join')?.showModal();

const shelf = $('.shelf');
if (shelf && shelf.children.length > 1) {
  const controls = $('.shelf-controls');
  const play = $('.playback');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let playing = !motion.matches;
  let direction = 1;
  let timer;
  function schedule() {
    clearTimeout(timer);
    if (playing && !controls.hidden && !document.hidden && !shelf.matches(':focus-within, :hover')) {
      timer = setTimeout(() => slide(direction, true), 4600);
    }
  }
  function slide(step, automatic = false) {
    const end = shelf.scrollWidth - shelf.clientWidth;
    const width = shelf.children[1].offsetLeft - shelf.children[0].offsetLeft;
    const atEdge = step > 0 ? shelf.scrollLeft >= end - 2 : shelf.scrollLeft <= 2;
    direction = automatic && atEdge ? -step : step;
    const left = !automatic && atEdge ? (step > 0 ? 0 : end) : shelf.scrollLeft + direction * width;
    shelf.scrollTo({left, behavior:motion.matches ? 'instant' : 'smooth'});
    schedule();
  }
  function setPlaying(value) {
    playing = value;
    play.setAttribute('aria-label', playing ? '자동 넘김 일시 정지' : '자동 넘김 시작');
    play.querySelector('path').setAttribute('d', playing ? 'M8 5v14M16 5v14' : 'M7 4l12 8-12 8z');
    schedule();
  }
  controls.querySelector('.prev').onclick = () => slide(-1);
  controls.querySelector('.next').onclick = () => slide(1);
  play.onclick = () => setPlaying(!playing);
  motion.onchange = () => setPlaying(!motion.matches);
  shelf.onpointerenter = shelf.onfocusin = () => clearTimeout(timer);
  shelf.onpointerleave = shelf.onscroll = schedule;
  shelf.onfocusout = () => requestAnimationFrame(schedule);
  document.addEventListener('visibilitychange', schedule);
  new ResizeObserver(() => {
    controls.hidden = shelf.scrollWidth <= shelf.clientWidth + 1;
    schedule();
  }).observe(shelf);
  setPlaying(playing);
}
