// Lancer : node demo-agences-immobilieres/test-qualification.js
const { qualifierDemande } = require('./qualification-immo');
const demandes = require('./demandes-exemple.json');
let ok = 0;
for (const d of demandes) {
  const r = qualifierDemande(d);
  const pass = r.niveau === d.attendu;
  if (pass) ok++;
  console.log(`${pass ? '✔' : '✘'} ${d.nom.padEnd(22)} score ${String(r.score).padStart(3)}/100  ${r.niveau.padEnd(6)}  → ${r.action}`);
}
console.log(`\n${ok}/${demandes.length} demandes classées comme attendu`);
process.exit(ok === demandes.length ? 0 : 1);
