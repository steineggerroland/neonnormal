import { readFile, readdir, access } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import assert from 'node:assert/strict';
import { load } from 'cheerio';

const root = resolve('dist');
async function walk(dir) {
  const entries = await readdir(dir, { withFileTypes: true });
  return (
    await Promise.all(
      entries.map((e) => (e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)])),
    )
  ).flat();
}
const files = (await walk(root)).filter((p) => p.endsWith('.html'));
assert(files.length >= 7, 'Expected public pages and legal pages.');
for (const file of files) {
  const html = await readFile(file, 'utf8');
  const $ = load(html);
  assert.equal($('html').attr('lang'), 'de', file);
  assert.equal($('h1').length, 1, `One H1 required: ${file}`);
  assert.equal($('main').length, 1, file);
  assert($('title').text().length > 0, file);
  assert.equal($('link[rel="canonical"]').length, 1, file);
  assert(!html.includes('premiumtext'), `Generator placeholders: ${file}`);
  const ids = $('[id]')
    .map((_, el) => $(el).attr('id'))
    .get();
  assert.equal(new Set(ids).size, ids.length, `Duplicate IDs: ${file}`);
  for (const img of $('img').toArray())
    assert($(img).attr('alt') !== undefined, `Missing image alt: ${file}`);
  for (const el of $('[href], [src]').toArray()) {
    const value = $(el).attr('href') ?? $(el).attr('src');
    if (!value || (!value.startsWith('/') && !value.startsWith('#'))) continue;
    const url = new URL(
      value,
      `https://neonnormal.eu/${file.slice(root.length + 1).replace(/index.html$/, '')}`,
    );
    let target = resolve(root, '.' + decodeURIComponent(url.pathname));
    if (url.pathname.endsWith('/')) target = join(target, 'index.html');
    assert(target.startsWith(root + '/'), 'Local path escaped build.');
    await access(target);
    if (url.hash && target.endsWith('.html')) {
      const other = load(await readFile(target, 'utf8'));
      assert(
        other('[id]')
          .toArray()
          .some((n) => other(n).attr('id') === decodeURIComponent(url.hash.slice(1))),
        `Broken anchor ${value} in ${file}`,
      );
    }
  }
}
console.log(
  `Verified ${files.length} pages: links, anchors, headings, images and generator placeholders.`,
);
