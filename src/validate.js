// n8n Code node "Validate & normalize" (mode: run once for all items)
const out = [];
for (const item of $input.all()) {
  const raw = item.json.body ?? item.json;
  const clean = (v) => (typeof v === 'string' ? v.trim() : v);

  const lead = {
    name: clean(raw.name) || '',
    email: (clean(raw.email) || '').toLowerCase(),
    company: clean(raw.company) || '',
    company_size: Number(raw.company_size) || 0,
    budget_usd: Number(raw.budget_usd) || 0,
    timeline: (clean(raw.timeline) || '').toLowerCase(),
    source: (clean(raw.source) || 'website').toLowerCase(),
    message: clean(raw.message) || '',
  };

  const errors = [];
  if (!lead.name) errors.push('name is required');
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(lead.email)) errors.push('email is invalid');
  if (!lead.company) errors.push('company is required');

  out.push({ json: { ...lead, valid: errors.length === 0, errors } });
}
return out;
