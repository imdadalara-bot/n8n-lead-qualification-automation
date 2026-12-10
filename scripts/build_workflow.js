// Builds the importable n8n workflow JSON from the tested Code-node scripts.
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');
const out = path.join(root, 'workflow/lead-intake-workflow.json');
const { randomUUID } = require('crypto');

const boolCond = (left, op = 'true') => ({
  options: { caseSensitive: true, leftValue: '', typeValidation: 'strict' },
  conditions: [{ id: randomUUID(), leftValue: left, rightValue: '', operator: { type: 'boolean', operation: op, singleValue: true } }],
  combinator: 'and',
});
const strCond = (left, right) => ({
  options: { caseSensitive: true, leftValue: '', typeValidation: 'strict' },
  conditions: [{ id: randomUUID(), leftValue: left, rightValue: right, operator: { type: 'string', operation: 'equals' } }],
  combinator: 'and',
});
const setNode = (name, action, owner, x, y) => ({
  id: randomUUID(), name, type: 'n8n-nodes-base.set', typeVersion: 3.4, position: [x, y],
  parameters: {
    assignments: { assignments: [
      { id: randomUUID(), name: 'next_action', value: action, type: 'string' },
      { id: randomUUID(), name: 'owner', value: owner, type: 'string' },
    ] },
    includeOtherFields: true,
    options: {},
  },
});

const nodes = [
  {
    id: randomUUID(), name: 'New lead (webhook)', type: 'n8n-nodes-base.webhook', typeVersion: 2, position: [0, 300],
    webhookId: randomUUID(),
    parameters: { httpMethod: 'POST', path: 'lead-intake', responseMode: 'responseNode', options: {} },
  },
  {
    id: randomUUID(), name: 'Validate & normalize', type: 'n8n-nodes-base.code', typeVersion: 2, position: [220, 300],
    parameters: { jsCode: fs.readFileSync(path.join(root, 'src/validate.js'), 'utf8') },
  },
  {
    id: randomUUID(), name: 'Is lead valid?', type: 'n8n-nodes-base.if', typeVersion: 2, position: [440, 300],
    parameters: { conditions: boolCond('={{ $json.valid }}'), options: {} },
  },
  {
    id: randomUUID(), name: 'Score lead', type: 'n8n-nodes-base.code', typeVersion: 2, position: [660, 200],
    parameters: { jsCode: fs.readFileSync(path.join(root, 'src/score.js'), 'utf8') },
  },
  {
    id: randomUUID(), name: 'Route by tier', type: 'n8n-nodes-base.switch', typeVersion: 3, position: [880, 200],
    parameters: {
      rules: { values: [
        { conditions: strCond('={{ $json.tier }}', 'hot'), renameOutput: true, outputKey: 'Hot' },
        { conditions: strCond('={{ $json.tier }}', 'warm'), renameOutput: true, outputKey: 'Warm' },
        { conditions: strCond('={{ $json.tier }}', 'cold'), renameOutput: true, outputKey: 'Cold' },
      ] },
      options: {},
    },
  },
  setNode('Hot: alert sales', 'Call within 1 hour; alert posted to sales channel', 'sales', 1100, 40),
  setNode('Warm: nurture sequence', 'Add to 3-email nurture sequence; follow up in 7 days', 'marketing', 1100, 200),
  setNode('Cold: archive', 'Store in CRM as cold; monthly newsletter only', 'none', 1100, 360),
  {
    id: randomUUID(), name: 'Reply 200 (qualified)', type: 'n8n-nodes-base.respondToWebhook', typeVersion: 1.1, position: [1320, 200],
    parameters: {
      respondWith: 'json',
      responseBody: '={{ { status: "accepted", name: $json.name, company: $json.company, score: $json.score, tier: $json.tier, next_action: $json.next_action, owner: $json.owner, reasons: $json.score_reasons } }}',
      options: { responseCode: 200 },
    },
  },
  {
    id: randomUUID(), name: 'Reply 400 (invalid)', type: 'n8n-nodes-base.respondToWebhook', typeVersion: 1.1, position: [660, 420],
    parameters: {
      respondWith: 'json',
      responseBody: '={{ { status: "rejected", errors: $json.errors } }}',
      options: { responseCode: 400 },
    },
  },
  {
    id: randomUUID(), name: 'Sticky: about', type: 'n8n-nodes-base.stickyNote', typeVersion: 1, position: [-40, -40],
    parameters: {
      width: 520, height: 220,
      content: '## Lead intake & qualification\nA form posts a lead to the webhook. The workflow cleans and validates it, scores it (budget, company size, timeline, source), routes it Hot / Warm / Cold with a next action, and answers the form instantly.\n\nTo go live: replace the three Set nodes with Slack / Gmail / HubSpot or Google Sheets nodes.',
    },
  },
];

const link = (to, index = 0) => ({ node: to, type: 'main', index });
const connections = {
  'New lead (webhook)': { main: [[link('Validate & normalize')]] },
  'Validate & normalize': { main: [[link('Is lead valid?')]] },
  'Is lead valid?': { main: [[link('Score lead')], [link('Reply 400 (invalid)')]] },
  'Score lead': { main: [[link('Route by tier')]] },
  'Route by tier': { main: [[link('Hot: alert sales')], [link('Warm: nurture sequence')], [link('Cold: archive')]] },
  'Hot: alert sales': { main: [[link('Reply 200 (qualified)')]] },
  'Warm: nurture sequence': { main: [[link('Reply 200 (qualified)')]] },
  'Cold: archive': { main: [[link('Reply 200 (qualified)')]] },
};

const workflow = {
  name: 'Lead intake & qualification (BPMN demo)',
  nodes, connections,
  settings: { executionOrder: 'v1' },
  pinData: {},
};
fs.writeFileSync(out, JSON.stringify(workflow, null, 2));
console.log('nodes:', nodes.length, 'bytes:', fs.statSync(out).size);
