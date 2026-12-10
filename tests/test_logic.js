// Runs the two Code-node scripts outside n8n with sample leads.
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');
const run = (file, items) => {
  const fn = new Function('$input', fs.readFileSync(path.join(root, 'src', file), 'utf8'));
  return fn({ all: () => items });
};
const samples = JSON.parse(fs.readFileSync(path.join(__dirname, 'sample_leads.json'), 'utf8'));
let failures = 0;
for (const s of samples) {
  const validated = run('validate.js', [{ json: { body: s.input } }]);
  let result = validated[0].json;
  if (result.valid) result = run('score.js', validated)[0].json;
  const got = result.valid ? result.tier : 'invalid';
  const ok = got === s.expected;
  if (!ok) failures++;
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${s.label.padEnd(28)} expected=${s.expected.padEnd(7)} got=${got.padEnd(7)} score=${result.score ?? '-'} ${result.errors?.length ? result.errors.join('; ') : ''}`);
}
console.log(failures ? `${failures} failure(s)` : 'All tests passed');
process.exit(failures ? 1 : 0);
