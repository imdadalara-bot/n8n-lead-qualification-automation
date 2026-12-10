// n8n Code node "Score lead" (mode: run once for all items)
const out = [];
for (const item of $input.all()) {
  const l = item.json;
  let score = 0;
  const reasons = [];

  // Budget (max 40)
  if (l.budget_usd >= 5000) { score += 40; reasons.push('budget >= $5k'); }
  else if (l.budget_usd >= 1000) { score += 25; reasons.push('budget $1k-5k'); }
  else if (l.budget_usd > 0) { score += 10; reasons.push('small budget'); }

  // Company size (max 25)
  if (l.company_size >= 50) { score += 25; reasons.push('50+ employees'); }
  else if (l.company_size >= 10) { score += 15; reasons.push('10-49 employees'); }
  else if (l.company_size > 0) { score += 5; reasons.push('under 10 employees'); }

  // Timeline (max 25)
  const timelinePoints = { asap: 25, 'this month': 20, 'this quarter': 12, later: 3 };
  if (timelinePoints[l.timeline] !== undefined) {
    score += timelinePoints[l.timeline];
    reasons.push('timeline: ' + l.timeline);
  }

  // Source (max 10)
  if (l.source === 'referral') { score += 10; reasons.push('referral'); }
  else if (l.source === 'linkedin') { score += 6; reasons.push('linkedin'); }

  const tier = score >= 70 ? 'hot' : score >= 40 ? 'warm' : 'cold';
  out.push({ json: { ...l, score, tier, score_reasons: reasons, scored_at: new Date().toISOString() } });
}
return out;
