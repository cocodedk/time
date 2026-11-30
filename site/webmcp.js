// WebMCP tools for time.cocode.dk: an AI agent in the visitor's browser can read and search the notes
// through typed tools instead of scraping. Every answer is read from the page or from the site's own
// /search.json at call time; nothing goes to another host. API: document.modelContext.registerTool, a draft.

import { localeOf, matches, words } from './search-text.js';

const SITE = 'time.cocode.dk';
const INDEX_URL = '/search.json';
const LANGUAGES = ['en', 'fa'];
const MAX_QUERY_CHARS = 200;
const MAX_ID_CHARS = 128;
const MAX_TEXT_CHARS = 20000;
const NAMES = ['describe', 'search_notes', 'get_section'];
const READ_ONLY = { readOnlyHint: true };
const NO_INPUT = { type: 'object', properties: {}, additionalProperties: false };

// An agent's input is not checked against inputSchema by the browser, so every tool starts from here.
const given = (input) => (input && typeof input === 'object' && !Array.isArray(input) ? input : {});
const clip = (value, max) => Array.from(typeof value === 'string' ? value.trim() : '').slice(0, max).join('');
const refuse = (error, extra = {}) => ({ ok: false, error, ...extra });
const text = (el) => (el ? el.textContent.replace(/\s+/g, ' ').trim() : '');
const pageLang = () => (LANGUAGES.includes(document.documentElement.lang) ? document.documentElement.lang : 'en');

// Note pages have sections in the note body; the home page has its groups and panels.
const sectionEls = () => Array.from(document.querySelectorAll('.note-body > section[id], main.home section[id]'));
const sections = () => sectionEls().map((s) => ({ id: s.id, heading: text(s.querySelector('h2')) }));

function otherLanguage() {
  const link = Array.from(document.querySelectorAll('link[rel="alternate"][hreflang]'))
    .find((l) => LANGUAGES.includes(l.hreflang) && l.hreflang !== pageLang());
  return link ? { code: link.hreflang, url: link.href } : null;
}

let index = null;
async function loadIndex() {
  if (!index) index = fetch(INDEX_URL).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  const data = await index;
  if (!data) index = null;
  return data;
}

// Pure, so it can be tested without a browser: the notes of one language whose title, description or
// group holds every word of the query; an empty query lists them all.
export function searchIndex(data, input, fallbackLang) {
  const args = given(input);
  const lang = args.language === undefined ? fallbackLang : args.language;
  if (!LANGUAGES.includes(lang)) return refuse('language must be "en" or "fa"', { languages: LANGUAGES });
  if (args.query !== undefined && typeof args.query !== 'string') return refuse('query must be a string');
  const terms = words(clip(args.query, MAX_QUERY_CHARS), localeOf(lang));
  const notes = (data && Array.isArray(data[lang]) ? data[lang] : [])
    .filter((n) => matches(`${n.title} ${n.description} ${n.group}`, terms, localeOf(lang)));
  return { ok: true, language: lang, count: notes.length, notes };
}

function tools() {
  return [
    {
      name: 'describe',
      title: 'What is on this page',
      description: 'Returns what this page of the time.cocode.dk library is (home or a note), its language, title, one-line description, the points of its "In brief" box (empty when it has none), its sections with their ids (for get_section), the same page in the other language (English or Persian) and the other tools.',
      inputSchema: NO_INPUT,
      annotations: READ_ONLY,
      execute: async () => ({
        ok: true, site: SITE, language: pageLang(),
        page: document.querySelector('main.home') ? 'home' : 'note',
        title: text(document.querySelector('h1')),
        description: document.querySelector('meta[name="description"]')?.content || '',
        brief: Array.from(document.querySelectorAll('.brief li'), text),
        sections: sections(), other_language: otherLanguage(), tools: NAMES,
      }),
    },
    {
      name: 'search_notes',
      title: 'Search the notes',
      description: 'Finds notes whose title, description or topic group contain every word of the query, in English ("en") or Persian ("fa"); the default is the page language. Returns each note\'s slug, title, description, group and URL. An empty query lists all notes.',
      inputSchema: {
        type: 'object',
        properties: {
          query: { type: 'string', description: 'Words to look for, for example "solstice" or "گاه‌شماری".' },
          language: { type: 'string', enum: LANGUAGES, description: 'Which language to search; the page language by default.' },
        },
        additionalProperties: false,
      },
      annotations: READ_ONLY,
      execute: async (input) => {
        const data = await loadIndex();
        if (!data) return refuse('the search index could not be loaded; try again');
        return searchIndex(data, input, pageLang());
      },
    },
    {
      name: 'get_section',
      title: 'Read one section',
      description: 'Returns the full text of one section of this page, by an id that describe lists; an unknown id returns the valid ids. Text is in the page language.',
      inputSchema: {
        type: 'object',
        properties: { id: { type: 'string', description: 'A section id from describe.' } },
        required: ['id'],
        additionalProperties: false,
      },
      annotations: READ_ONLY,
      execute: async (input) => {
        const id = clip(given(input).id, MAX_ID_CHARS);
        const el = sectionEls().find((s) => s.id === id);
        if (!el) return refuse('unknown section id', { valid_ids: sections().map((s) => s.id) });
        const full = text(el);
        return {
          ok: true, id, heading: text(el.querySelector('h2')),
          text: clip(full, MAX_TEXT_CHARS), truncated: Array.from(full).length > MAX_TEXT_CHARS,
        };
      },
    },
  ];
}

// Resolves to the names the browser really holds. Fired and forgotten, so it never rejects.
export async function initWebMcp() {
  const registry = typeof document === 'undefined' ? null : document.modelContext;
  if (!registry || typeof registry.registerTool !== 'function') return [];
  await Promise.all(tools().map((tool) => Promise.resolve()
    .then(() => registry.registerTool(tool))
    .catch(() => { /* one refused tool must not take the others with it */ })));
  const held = await Promise.resolve().then(() => registry.getTools()).catch(() => []);
  return (Array.isArray(held) ? held : []).map((t) => t && t.name).filter((n) => NAMES.includes(n));
}

initWebMcp();
