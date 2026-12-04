/* Crew Simulation: crew builder (Stage 3). All text is inserted with textContent (no HTML injection). */
(function () {
  'use strict';
  const root = document.getElementById('crew-sim');
  if (!root) return;

  const FILM_ID = Number(root.dataset.filmId);
  const MAX_SLOTS = 100;            // no real limit, only a safety net (same as the server)
  // job names used by the "original team" buttons of the page -> simulator roles
  const JOB_ROLE = {'Director': 'Director', 'Director of Photography': 'Cinematographer',
    'Original Music Composer': 'Composer', 'Screenplay': 'Writer', 'Editor': 'Editor', 'Producer': 'Producer'};
  const $ = id => document.getElementById(id);
  const sugCache = {};
  let slots = [], nextId = 1, openId = null, searchSeq = 0, timer = null;

  // ---------------------------------------------------------------- helpers
  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function button(cls, text, onclick) {
    const b = el('button', cls, text);
    b.type = 'button';
    if (onclick) b.onclick = onclick;
    return b;
  }
  function avatar(person) {
    if (person && person.photo) {
      const i = el('img', 'avatar');
      i.src = person.photo; i.alt = ''; i.loading = 'lazy';
      return i;
    }
    return el('span', 'avatar avatar--none', person ? (person.name || '?').charAt(0) : '+');
  }
  function facts(p) {
    if (p.n_films == null) return '';
    return p.n_films + (p.n_films === 1 ? ' film' : ' films') + ' · ' + p.reliability;
  }
  function say(text, kind) {
    const m = $('sim-msg');
    m.textContent = text || '';
    m.className = 'sim-msg' + (kind ? ' sim-msg--' + kind : '');
  }
  async function api(url, body) {
    const opts = body ? {method: 'POST', headers: {'Content-Type': 'application/json'},
                         body: JSON.stringify(body)} : {};
    let r, d = {};
    try { r = await fetch(url, opts); }
    catch (e) { throw new Error('Cannot reach the server. Check your connection.'); }
    try { d = await r.json(); } catch (e) { /* not JSON */ }
    if (!r.ok) throw new Error(d.error || 'Server error. Please try again.');
    return d;
  }
  const usedIds = exceptId => new Set(slots.filter(s => s.person && s.id !== exceptId)
                                           .map(s => s.person.person_id));
  const crewBody = () => slots.map(s => ({person_id: s.person.person_id, role: s.role}));
  const shown = s => s.person.name + (s.character && s.character.trim() ? ' as ' + s.character.trim() : '');

  // ------------------------------------------------------------------ slots
  function render() {
    const box = $('sim-slots');
    box.replaceChildren();
    slots.forEach(s => {
      const card = el('div', 'sim-slot' + (s.person ? ' sim-slot--filled' : '') +
                             (s.id === openId ? ' sim-slot--open' : ''));
      const main = button('sim-slot__main', '', () => openPicker(s.id));
      main.appendChild(avatar(s.person));
      const text = el('span', 'sim-slot__text');
      text.appendChild(el('span', 'sim-slot__role', s.role));
      text.appendChild(el('span', 'sim-slot__name', s.person ? s.person.name : 'not chosen'));
      if (s.person && facts(s.person)) text.appendChild(el('span', 'sim-slot__meta', facts(s.person)));
      main.appendChild(text);
      const x = button('sim-x', '×', () => removeSlot(s.id));
      x.title = 'Remove this slot';
      x.setAttribute('aria-label', 'Remove ' + s.role + ' slot');
      card.append(main, x);
      if (s.person) {                                    // rename tool: "Tom Holland as Spider-Man"
        const rename = el('input', 'sim-rename');
        rename.type = 'text'; rename.maxLength = 40; rename.value = s.character || '';
        rename.placeholder = s.role === 'Actor' ? 'Plays as… (e.g. Spider-Man)' : 'Label… (optional)';
        rename.setAttribute('aria-label', 'Rename ' + s.person.name);
        rename.oninput = () => { s.character = rename.value.slice(0, 40); };
        card.appendChild(rename);
      }
      box.appendChild(card);
    });
    const full = slots.length >= 2 && slots.every(s => s.person);
    $('sim-run').disabled = !full;
    $('sim-run-hint').textContent = full ? '' :
      (slots.length < 2 ? 'Add at least 2 roles and fill all slots to simulate' : 'Fill all slots to simulate');
  }
  function addRole(role) {
    const want = Math.max(1, Math.min(20, parseInt($('sim-qty').value, 10) || 1));   // "×5 Actor"
    const n = Math.min(want, MAX_SLOTS - slots.length);
    if (n <= 0) { say('Maximum ' + MAX_SLOTS + ' slots.', 'warn'); return; }
    for (let i = 0; i < n; i++) slots.push({id: nextId++, role: role, person: null});
    $('sim-qty').value = 1;
    say(n > 1 ? 'Added ' + n + ' ' + role + ' slots.' : '');
    render();
  }
  function removeSlot(id) {
    slots = slots.filter(s => s.id !== id);
    if (openId === id) closePicker();
    $('sim-result').replaceChildren();
    render();
  }
  function resetCrew() {
    slots = [];
    closePicker();
    $('sim-result').replaceChildren();
    say('');
    render();
  }

  // ----------------------------------------------------------------- picker
  function closePicker() {
    openId = null;
    $('sim-picker').hidden = true;
    $('sim-picker').replaceChildren();
    render();
  }
  function roleOfChip(c) {
    return c.dataset.type === 'actor' ? 'Actor' : JOB_ROLE[c.dataset.job];
  }
  // suggestions = the replacements the page already gives for the original people of this role
  async function suggestionsFor(role) {
    if (sugCache[role]) return sugCache[role];
    const originals = [...document.querySelectorAll('.team-chip')]
      .filter(c => roleOfChip(c) === role).slice(0, 3);
    const lists = await Promise.all(originals.map(c =>
      api('/api/replacements?' + new URLSearchParams({film_id: FILM_ID, type: c.dataset.type,
                                                      name: c.dataset.name, job: c.dataset.job || ''}))
        .then(d => d.replacements.map(r => Object.assign({}, r, {replaces: c.dataset.name})))
        .catch(() => [])));
    const seen = new Set(), out = [];
    lists.flat().forEach(r => {
      if (r.person_id && !seen.has(r.person_id)) { seen.add(r.person_id); out.push(r); }
    });
    sugCache[role] = out.slice(0, 8);
    return sugCache[role];
  }
  function personItem(p, sub, onPick) {
    const b = button('sim-person', '', () => onPick(p));
    b.appendChild(avatar(p));
    const t = el('span', 'sim-person__text');
    t.appendChild(el('span', 'sim-person__name', p.name));
    const meta = [sub, facts(p)].filter(Boolean).join(' · ');
    if (meta) t.appendChild(el('span', 'sim-person__meta', meta));
    b.appendChild(t);
    return b;
  }
  function openPicker(id) {
    const slot = slots.find(s => s.id === id);
    if (!slot) return;
    openId = id;
    const box = $('sim-picker');
    box.hidden = false;
    box.replaceChildren();

    const head = el('div', 'sim-picker__head');
    head.appendChild(el('strong', '', 'Choose: ' + slot.role));
    head.appendChild(button('sim-x', '×', closePicker));
    box.appendChild(head);

    const note = el('p', 'kit-note sim-pmsg');                       // short messages
    const choose = p => {
      if (usedIds(id).has(p.person_id)) { note.textContent = p.name + ' is already in your crew.'; return; }
      slot.character = '';                               // new person -> new label
      slot.person = {person_id: p.person_id, name: p.name, photo: p.photo || null,
                     n_films: p.n_films == null ? null : p.n_films, reliability: p.reliability || ''};
      $('sim-result').replaceChildren();
      closePicker();
    };

    box.appendChild(el('div', 'sim-picker__label', 'Suggestions (replacements for the original team)'));
    const sug = el('div', 'sim-list');
    sug.appendChild(el('p', 'kit-note', 'Loading suggestions…'));
    box.appendChild(sug);

    const other = button('sim-btn sim-btn--ghost', '+ Other');
    box.appendChild(other);
    const search = el('div', 'sim-search');
    search.hidden = true;
    const input = el('input');
    input.type = 'search'; input.maxLength = 60; input.placeholder = 'Type a name…';
    input.setAttribute('aria-label', 'Search a person');
    const results = el('div', 'sim-list');
    search.append(input, results);
    box.append(search, note);

    other.onclick = () => { search.hidden = false; input.focus(); note.textContent = 'Type a name to search.'; };
    input.oninput = () => {
      clearTimeout(timer);
      const q = input.value.trim();
      if (!q) { results.replaceChildren(); note.textContent = 'Type a name to search.'; return; }
      timer = setTimeout(async () => {                                // wait 300 ms after typing
        const seq = ++searchSeq;
        try {
          const d = await api('/api/people/search?' + new URLSearchParams({q: q, role: slot.role}));
          if (seq !== searchSeq) return;                             // an newer search is running
          results.replaceChildren(...d.people.map(p => personItem(p, '', choose)));
          note.textContent = d.people.length ? '' : 'No person found for “' + q + '”.';
        } catch (e) {
          if (seq === searchSeq) { results.replaceChildren(); note.textContent = 'Search failed. Please try again.'; }
        }
      }, 300);
    };

    suggestionsFor(slot.role).then(list => {
      if (openId !== id) return;
      const free = list.filter(p => !usedIds(id).has(p.person_id));
      sug.replaceChildren(...(free.length ? free.map(p => personItem(p, 'replaces ' + p.replaces, choose))
        : [el('p', 'kit-note', 'No suggestion for this role in the original team. Use “+ Other”.')]));
    }).catch(() => {
      sug.replaceChildren(el('p', 'kit-note', 'Could not load suggestions. Use “+ Other”.'));
    });
    render();
    box.scrollIntoView({block: 'nearest'});
  }

  // ---------------------------------------------------------- suggest + run
  async function suggestBest() {
    if (!slots.length) { say('Add at least one role first.', 'warn'); return; }
    if (slots.every(s => s.person)) {
      say('All slots are filled. Remove a person to get a suggestion for that slot.', 'warn');
      return;
    }
    const btn = $('sim-suggest');
    btn.disabled = true;
    say('Looking for the best crew…');
    try {
      const d = await api('/api/suggest-crew', {film_id: FILM_ID, slots: slots.map(s =>
        ({role: s.role, person_id: s.person ? s.person.person_id : null}))});
      d.crew.forEach((c, i) => {                                      // locked slots stay as they are
        if (!slots[i].person && c.person_id) {
          slots[i].person = {person_id: c.person_id, name: c.name, photo: c.photo,
                             n_films: c.n_films, reliability: c.reliability};
        }
      });
      $('sim-result').replaceChildren();
      render();
      say('Best crew found from the data. You can change anyone.' +
          (d.unfilled.length ? ' Some slots could not be filled (no matching person).' : ''), 'ok');
    } catch (e) {
      say(e.message, 'error');
    } finally {
      btn.disabled = false;
    }
  }
  async function run() {
    const btn = $('sim-run');
    btn.disabled = true;
    say('Simulating…');
    try {
      const d = await api('/api/simulate', {film_id: FILM_ID, crew: crewBody()});
      say('');
      const card = el('div', 'sim-explain');
      card.appendChild(el('div', 'sim-provisional', 'Final score: ' + d.final_score + ' (' + d.label + ')'));
      card.appendChild(el('div', 'kit-note', 'Your crew: ' + slots.map(shown).join(', ')));
      const ul = el('ul', 'kit-explain');
      (d.explanation || []).forEach(line => ul.appendChild(el('li', '', line)));
      card.appendChild(ul);
      card.appendChild(el('p', 'kit-note', 'Estimate based on past films. Not a guarantee of success. ' +
                                           'Names given with “as …” are for display only.'));
      $('sim-result').replaceChildren(card);
    } catch (e) {
      say(e.message, 'error');
    } finally {
      render();
    }
  }

  // ----------------------------------------------------------------- wiring
  $('sim-add').onclick = e => { e.stopPropagation(); $('sim-role-menu').hidden = !$('sim-role-menu').hidden; };
  document.addEventListener('click', () => { $('sim-role-menu').hidden = true; });
  $('sim-role-menu').onclick = e => e.stopPropagation();          // typing the number keeps it open
  $('sim-qty-minus').onclick = () => { $('sim-qty').value = Math.max(1, ($('sim-qty').value | 0) - 1); };
  $('sim-qty-plus').onclick = () => { $('sim-qty').value = Math.min(20, ($('sim-qty').value | 0) + 1); };
  root.querySelectorAll('#sim-role-menu .sim-menu__item').forEach(b => {
    b.onclick = () => { addRole(b.dataset.role); $('sim-role-menu').hidden = true; };
  });
  $('sim-suggest').onclick = suggestBest;
  $('sim-reset').onclick = resetCrew;
  $('sim-run').onclick = run;
  render();
})();
