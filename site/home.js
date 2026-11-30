// Home page only: fills "today in eight calendars" from the browser's own calendars and filters the
// note lists as the visitor types. Nothing here makes a network request.

import { localeOf, matches, words } from './search-text.js';

const lang = document.documentElement.lang;
const locale = localeOf(lang);
const DATE = { year: 'numeric', month: 'long', day: 'numeric' };

// The Chinese year is named by its stem (element) and branch (animal); see the sexagenary-cycle note.
const ELEMENTS = { en: ['Wood', 'Fire', 'Earth', 'Metal', 'Water'], fa: ['چوب', 'آتش', 'خاک', 'فلز', 'آب'] };
const STEMS = ['jia', 'yi', 'bing', 'ding', 'wu', 'ji', 'geng', 'xin', 'ren', 'gui'];
const ANIMALS = {
  en: ['Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake', 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig'],
  fa: ['موش', 'گاو', 'ببر', 'خرگوش', 'اژدها', 'مار', 'اسب', 'بز', 'میمون', 'خروس', 'سگ', 'خوک'],
};
const BRANCHES = ['zi', 'chou', 'yin', 'mao', 'chen', 'si', 'wu', 'wei', 'shen', 'you', 'xu', 'hai'];

function chinese(now) {
  const parts = Object.fromEntries(new Intl.DateTimeFormat('en-u-ca-chinese', { year: 'numeric', month: 'numeric', day: 'numeric' })
    .formatToParts(now).map((p) => [p.type, p.value]));
  // relatedYear is the Gregorian year in which this Chinese year began; 4 CE was a jia-zi year.
  const cycle = Number(parts.relatedYear) - 4;
  const stem = ((cycle % 10) + 10) % 10;
  const branch = ((cycle % 12) + 12) % 12;
  const yearName = `${STEMS[stem]}-${BRANCHES[branch]}`;
  const name = lang === 'fa' ? `${ANIMALS.fa[branch]} ${ELEMENTS.fa[Math.floor(stem / 2)]}` : `${ELEMENTS.en[Math.floor(stem / 2)]} ${ANIMALS.en[branch]}`;
  const n = (v) => Number(v).toLocaleString(locale);
  return lang === 'fa'
    ? `روز ${n(parts.day)} ماه ${n(parts.month)}، سال ${yearName} (${name})`
    : `Day ${parts.day} of month ${parts.month}, year ${yearName} (${name})`;
}

const today = document.querySelector('.today');
if (today) {
  const now = new Date();
  let shown = 0;
  for (const cell of today.querySelectorAll('td[data-cal]')) {
    try {
      cell.textContent = cell.dataset.cal === 'chinese' ? chinese(now)
        : new Intl.DateTimeFormat(locale, { ...DATE, calendar: cell.dataset.cal }).format(now);
      shown += 1;
    } catch {
      cell.closest('tr').remove();
    }
  }
  today.hidden = shown === 0;
}

const input = document.getElementById('q');
if (input) {
  const items = [...document.querySelectorAll('.groups li')];
  const groups = [...document.querySelectorAll('.groups .group')];
  const count = document.querySelector('.find .count');
  input.addEventListener('input', () => {
    const terms = words(input.value, locale);
    let found = 0;
    for (const li of items) {
      li.hidden = !matches(li.textContent, terms, locale);
      if (!li.hidden) found += 1;
    }
    for (const g of groups) g.hidden = !g.querySelector('li:not([hidden])');
    if (!terms.length) count.textContent = '';
    else count.textContent = found ? input.dataset.found.replace('{n}', found.toLocaleString(locale)) : input.dataset.none;
  });
}
