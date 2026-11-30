import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

test('project anchor identities and ordering remain stable', async () => {
  const projects = JSON.parse(
    await readFile(new URL('../src/data/projects.json', import.meta.url)),
  );
  assert.equal(new Set(projects.map((p) => p.id)).size, projects.length);
  assert.equal(new Set(projects.map((p) => p.order)).size, projects.length);
  assert(projects.some((p) => p.id === 'fachliche-modelle'));
});

test('method example retains individual and team contributions without project identifiers', async () => {
  const projects = JSON.parse(
    await readFile(new URL('../src/data/projects.json', import.meta.url)),
  );
  const text = JSON.stringify(projects.find((p) => p.id === 'fachliche-modelle'));
  assert.match(text, /Ich führte/);
  assert.match(text, /BDD/);
  assert.match(text, /Teamleistung/);
  assert.match(text, /eigenständiges Lehrbeispiel/);
});
