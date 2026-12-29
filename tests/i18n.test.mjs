import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {detectLanguage, UI_EN, t} from '../website/i18n.js';

assert.equal(detectLanguage('?lang=zh-CN', 'en', 'en-US'), 'zh-CN');
assert.equal(detectLanguage('', 'zh-CN', 'en-US'), 'zh-CN');
assert.equal(detectLanguage('', '', 'zh-CN'), 'zh-CN');
assert.equal(detectLanguage('?lang=en', 'zh-CN', 'zh-CN'), 'en');
assert.equal(detectLanguage('', '', 'en-GB'), 'en');
assert.equal(t('nav_library'), UI_EN.nav_library);

const pack = JSON.parse(await readFile(new URL('../data/i18n.zh-CN.json', import.meta.url)));
for (const key of Object.keys(UI_EN)) {
  assert(pack.ui[key], `missing Chinese UI string ${key}`);
}

const formats = JSON.parse(await readFile(new URL('../i18n/zh-CN/formats.json', import.meta.url)));
const recipes = JSON.parse(await readFile(new URL('../i18n/zh-CN/recipes.json', import.meta.url)));
const references = JSON.parse(await readFile(new URL('../i18n/zh-CN/references.json', import.meta.url)));
const library = JSON.parse(await readFile(new URL('../data/formats.json', import.meta.url)));
const catalogue = JSON.parse(await readFile(new URL('../data/catalogue.json', import.meta.url)));
const sourceRefs = JSON.parse(await readFile(new URL('../data/references.json', import.meta.url)));
assert.equal(Object.keys(formats.formats).length, library.formats.length);
assert.equal(Object.keys(recipes.recipes).length, catalogue.entries.length);
assert.equal(Object.keys(references).length, sourceRefs.length);
for (const format of library.formats) assert(formats.formats[format.id]?.name, format.id);
for (const entry of catalogue.entries) assert(recipes.recipes[entry.id]?.name, entry.id);

console.log(`Language helpers passed: ${Object.keys(UI_EN).length} UI strings.`);
