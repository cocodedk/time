// node --test tests/js : the parts of the WebMCP module that need no browser. The browser proof is probe.py.
import assert from 'node:assert/strict';
import test from 'node:test';

import { searchIndex, initWebMcp } from '../../site/webmcp.js';
import { fold, matches, words } from '../../site/search-text.js';

const DATA = {
  en: [
    { slug: 'solstices', title: 'Solstices and equinoxes', description: 'Turning points of the year', group: 'Sky' },
    { slug: 'maya', title: 'The Maya calendar', description: 'Long Count', group: 'Calendars of the world' },
  ],
  fa: [{ slug: 'iranian', title: 'گاه‌شماری‌های ایرانی', description: 'نوروز و یلدا', group: 'گاه‌شماری‌های جهان' }],
};

test('an empty query lists every note of the page language', () => {
  const out = searchIndex(DATA, {}, 'en');
  assert.deepEqual([out.ok, out.language, out.count], [true, 'en', 2]);
});

test('every word must match, across title, description and group', () => {
  assert.deepEqual(searchIndex(DATA, { query: 'maya long' }, 'en').notes.map((n) => n.slug), ['maya']);
  assert.equal(searchIndex(DATA, { query: 'maya solstice' }, 'en').count, 0);
  assert.equal(searchIndex(DATA, { query: 'calendars world' }, 'en').count, 1);
});

test('Persian search ignores the half-space and the Arabic ye', () => {
  assert.equal(searchIndex(DATA, { query: 'گاهشماري', language: 'fa' }, 'en').count, 1);
});

test('a language outside the list is refused with the valid ones', () => {
  assert.deepEqual(searchIndex(DATA, { language: 'de' }, 'en'), { ok: false, error: 'language must be "en" or "fa"', languages: ['en', 'fa'] });
});

test('a query that is not a string is refused', () => {
  assert.equal(searchIndex(DATA, { query: 5 }, 'en').ok, false);
});

test('an array or null input counts as no input', () => {
  assert.equal(searchIndex(DATA, ['maya'], 'en').count, 2);
  assert.equal(searchIndex(DATA, null, 'fa').count, 1);
});

test('a broken index gives an empty answer, not an error', () => {
  assert.equal(searchIndex({}, { query: 'x' }, 'en').count, 0);
});

test('without the WebMCP API the module does nothing', async () => {
  assert.deepEqual(await initWebMcp(), []);
});

test('folding helpers', () => {
  assert.equal(fold('Équinoxe', 'en-GB'), 'equinoxe');
  assert.deepEqual(words('  two   words ', 'en-GB'), ['two', 'words']);
  assert.equal(matches('Sundial', [], 'en-GB'), true);
});
