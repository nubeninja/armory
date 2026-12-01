// Fails if package.json, plugin.json and the archsmith entry in the armory
// marketplace.json disagree on the version. Run from plugins/archsmith.
// With a tag argument (archsmith-v1.2.3 or refs/tags/archsmith-v1.2.3) it also checks the tag matches.
'use strict';
const read = (f) => JSON.parse(require('node:fs').readFileSync(f, 'utf8'));
const market = read('../../.claude-plugin/marketplace.json');
const entry = market.plugins.find((p) => p.name === 'archsmith');
if (!entry) {
  console.error('archsmith is missing from the root .claude-plugin/marketplace.json');
  process.exit(1);
}
const versions = {
  'package.json': read('package.json').version,
  '.claude-plugin/plugin.json': read('.claude-plugin/plugin.json').version,
  'marketplace.json (archsmith entry)': entry.version,
};
const tag = (process.argv[2] || '').replace(/^refs\/tags\//, '').replace(/^archsmith-/, '').replace(/^v/, '');
if (tag) versions['git tag'] = tag;
const unique = new Set(Object.values(versions));
if (unique.size !== 1) {
  console.error('version mismatch:', versions);
  process.exit(1);
}
console.log(`all versions are ${[...unique][0]}`);
