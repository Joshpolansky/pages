// Search over the manual. The index is fetched when the search field is first used.
{
  const box = document.querySelector('.find'), input = box.querySelector('input');
  const count = box.querySelector('.count'), list = box.querySelector('ol');
  let index;
  const load = () => index ??= fetch(box.dataset.index)
    .then(r => { if (!r.ok) throw r.status; return r.json(); })
    .then(pages => pages.flatMap(p => p.sections.map(([id, head, text, over]) => ({
      title: p.title + (over && ` / ${over}`), head, text, url: p.url + (id && '#' + id),
      inTitle: `${p.title} ${over}`.toLowerCase(), inHead: head.toLowerCase(), inText: text.toLowerCase(),
    }))))
    .catch(e => { index = null; throw e; });

  const score = (s, words) => {
    let sum = 0;
    for (const w of words) {
      const n = (s.inHead.includes(w) ? 20 : 0) + (s.inTitle.includes(w) ? 8 : 0) + Math.min(s.inText.split(w).length - 1, 5);
      if (!n) return 0;
      sum += n;
    }
    return sum;
  };

  // The text around the first match, with every match marked.
  const excerpt = (s, words) => {
    const p = document.createElement('p');
    const first = Math.min(...words.map(w => s.inText.indexOf(w)).filter(i => i >= 0), s.text.length);
    const from = first === s.text.length ? 0 : Math.max(0, s.text.lastIndexOf(' ', Math.max(0, first - 40)) + 1);
    const cut = s.text.length > from + 150 ? s.text.lastIndexOf(' ', from + 150) : s.text.length;
    const part = s.text.slice(from, cut > from ? cut : from + 150), low = part.toLowerCase();
    let at = 0;
    while (at < part.length) {
      const next = words.map(w => [low.indexOf(w, at), w.length]).filter(m => m[0] >= 0).sort((a, b) => a[0] - b[0] || b[1] - a[1])[0];
      if (!next) break;
      const mark = document.createElement('mark');
      mark.textContent = part.slice(next[0], next[0] + next[1]);
      p.append(part.slice(at, next[0]), mark);
      at = next[0] + next[1];
    }
    p.prepend(from ? '… ' : '');
    p.append(part.slice(at), from + part.length < s.text.length ? ' …' : '');
    return p;
  };

  const search = async () => {
    const words = input.value.toLowerCase().split(/\s+/).filter(Boolean), asked = input.value;
    let found = [];
    if (words.join('').length < 2) count.textContent = '';
    else {
      try {
        found = (await load()).map(s => [score(s, words), s]).filter(f => f[0]).sort((a, b) => b[0] - a[0]);
      } catch {
        count.textContent = 'The search index could not be loaded.';
        return;
      }
      if (asked !== input.value) return;
      count.textContent = !found.length ? 'No matches.' : found.length > 12 ? `12 of ${found.length} matches` : `${found.length} match${found.length > 1 ? 'es' : ''}`;
    }
    list.replaceChildren(...found.slice(0, 12).map(([, s]) => {
      const li = document.createElement('li'), a = document.createElement('a'), b = document.createElement('b');
      a.href = s.url;
      b.textContent = s.head || s.title;
      a.append(b);
      if (s.head) a.append(Object.assign(document.createElement('small'), { textContent: s.title }));
      a.append(excerpt(s, words));
      li.append(a);
      return li;
    }));
    list.hidden = !found.length;
  };

  const close = () => { list.hidden = true; count.textContent = ''; };
  input.addEventListener('focus', () => { load().catch(() => {}); if (list.hidden && input.value) search(); });
  input.addEventListener('input', search);
  box.addEventListener('keydown', e => { if (e.key === 'Escape') { close(); input.focus(); } });
  list.addEventListener('click', e => { if (e.target.closest('a')) close(); });
  document.addEventListener('click', e => { if (!box.contains(e.target)) close(); });
}

// A picture opens at its full size, to be scrolled: a screenshot is not readable at a phone's width.
for (const img of document.querySelectorAll('.doc img')) {
  img.tabIndex = 0;
  img.setAttribute('role', 'button');
  const open = () => {
    const d = document.createElement('dialog'), big = new Image(img.naturalWidth);
    d.className = 'zoom';
    big.src = img.src;
    big.alt = img.alt;
    d.append(big);
    d.addEventListener('click', () => d.close());
    d.addEventListener('close', () => { d.remove(); img.focus(); });
    document.body.append(d);
    d.showModal();
  };
  img.addEventListener('click', open);
  img.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
}
