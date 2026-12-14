// Qualification d'une demande reçue par une agence immobilière.
// Même principe que src/score.js (score sur 100, raisons gardées),
// adapté aux projets immobiliers : vente, estimation, achat, location.

const PROJET = { vente: 35, estimation: 35, achat: 25, location: 10 };
const FINANCEMENT = { accord: 25, en_cours: 15, pas_commence: 0 };
const DELAI = { moins_3_mois: 25, '3_6_mois': 15, plus_6_mois: 5 };
const LIBELLE = { moins_3_mois: 'moins de 3 mois', '3_6_mois': '3 à 6 mois', plus_6_mois: 'plus de 6 mois',
  accord: 'accord bancaire obtenu', en_cours: 'en cours', pas_commence: 'pas commencé' };

function qualifierDemande(d) {
  let score = 0;
  const raisons = [];

  const projet = PROJET[d.projet] ?? 0;
  score += projet;
  raisons.push(`projet ${d.projet} (+${projet})`);

  // Un vendeur n'a pas de financement à prouver : son bien est le mandat.
  const fin = ['vente', 'estimation'].includes(d.projet) ? 20 : (FINANCEMENT[d.financement] ?? 0);
  score += fin;
  raisons.push(['vente', 'estimation'].includes(d.projet)
    ? `vendeur, pas de financement à vérifier (+${fin})`
    : `financement : ${LIBELLE[d.financement] || 'non précisé'} (+${fin})`);

  const delai = DELAI[d.delai] ?? 0;
  score += delai;
  raisons.push(`délai : ${LIBELLE[d.delai] || 'non précisé'} (+${delai})`);

  if (d.telephone) { score += 10; raisons.push('téléphone donné (+10)'); }
  if ((d.message || '').trim().length >= 40) { score += 5; raisons.push('message détaillé (+5)'); }

  score = Math.min(score, 100);
  const niveau = score >= 70 ? 'chaud' : score >= 40 ? 'tiède' : 'froid';

  const action = {
    chaud: 'Alerte immédiate au négociateur + créneau de rappel proposé',
    tiède: 'Réponse personnalisée + relance automatique à J+2',
    froid: 'Réponse + inscription aux alertes de nouveaux biens',
  }[niveau];

  const prenom = d.prenom || '';
  const objet = { vente: 'la vente de votre bien', estimation: "l'estimation de votre bien", achat: 'votre recherche', location: 'votre recherche de location' }[d.projet] || 'votre demande';
  const reponse = {
    chaud: `Bonjour ${prenom}, merci pour votre message concernant ${objet}. Un conseiller vous rappelle au plus vite, dès l'ouverture de l'agence si nous sommes fermés. Si vous préférez un autre moment, répondez simplement à ce message avec vos disponibilités.`,
    tiède: `Bonjour ${prenom}, merci pour votre message concernant ${objet}. Nous revenons vers vous très vite avec des propositions adaptées. Pouvez-vous nous préciser votre budget et vos critères principaux ?`,
    froid: `Bonjour ${prenom}, merci pour votre message. Nous vous inscrivons à nos alertes : vous recevrez les nouveaux biens qui correspondent à votre recherche dès leur mise en ligne.`,
  }[niveau];

  return { score, niveau, raisons, action, reponse };
}

module.exports = { qualifierDemande };
