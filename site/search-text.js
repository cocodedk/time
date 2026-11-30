// Text folding shared by the home page filter and the WebMCP search: lower case, Arabic-script letter forms
// unified and half-spaces removed, so ي matches ی and گاه‌شماری matches گاهشماری.
export const fold = (s, locale) => String(s).toLocaleLowerCase(locale).replace(/\u200c/g, '').replace(/ي/g, 'ی')
  .replace(/ك/g, 'ک').normalize('NFD').replace(/[\u0300-\u036f]/g, '');

// The locale used for case folding and dates on a page in this language.
export const localeOf = (lang) => (lang === 'fa' ? 'fa-IR' : 'en-GB');

// The words of a query, folded; an empty query has none.
export const words = (query, locale) => fold(query, locale).split(/\s+/).filter(Boolean);

// True when the text holds every word.
export const matches = (text, terms, locale) => {
  const folded = fold(text, locale);
  return terms.every((w) => folded.includes(w));
};
