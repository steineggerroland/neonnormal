import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

test('project anchor identities and ordering remain stable', async () => {
  const projects = JSON.parse(
    await readFile(new URL('../src/data/projects.json', import.meta.url)),
  );
  assert.equal(new Set(projects.map((p) => p.id)).size, projects.length);
  assert.equal(new Set(projects.map((p) => p.order)).size, projects.length);
  assert(projects.some((p) => p.id === 'containerlogistik'));
});

test('case study retains team attribution and separates preparation from the sprint', async () => {
  const projects = JSON.parse(
    await readFile(new URL('../src/data/projects.json', import.meta.url)),
  );
  const text = JSON.stringify(projects.find((p) => p.id === 'containerlogistik'));
  assert.match(text, /gemeinsame Teamleistung/);
  assert.match(text, /nach dieser Vorbereitung/);
  assert.match(text, /BDD-Einführung/);
});
