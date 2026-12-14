<p align="center">
  <img src="docs/images/cover.png" alt="Lead intake and qualification, automated in n8n" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/n8n-workflow-EA4B71?logo=n8n&logoColor=white" alt="n8n">
  <img src="https://img.shields.io/badge/BPMN-2.0-16161D" alt="BPMN 2.0">
  <img src="https://img.shields.io/badge/tests-4%2F4%20passing-2F7A12" alt="tests passing">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

# Lead intake & qualification automation (n8n)

A web form sends a lead. In under a second, this n8n workflow cleans it, checks it, gives it a score out of 100, routes it to the right next step (Hot, Warm or Cold) and answers the form.

I built it the way I build automations for clients: **map the process in BPMN first, then automate it, then test it.**

> 🇫🇷 **Version française pour agences immobilières : [demo-agences-immobilieres](demo-agences-immobilieres/)**

> Demo project with sample data. It runs on any n8n instance without credentials. Swap the three action nodes for Slack, Gmail, HubSpot or Google Sheets to use it for real.

---

## 1. The problem: leads handled by hand

Before automating anything, I map what really happens today and mark where time and leads are lost.

<p align="center"><img src="docs/images/bpmn-as-is.png" alt="As-is BPMN diagram of a manual lead process with four pain points" width="100%"></p>

## 2. The target process, in BPMN 2.0

Every step has one owner and one rule. The green steps are the ones the n8n workflow runs.

<p align="center"><img src="docs/images/bpmn-to-be.png" alt="To-be BPMN diagram of the automated lead intake process" width="100%"></p>

The source file [`bpmn/lead-intake-to-be.bpmn`](bpmn/lead-intake-to-be.bpmn) is standard BPMN 2.0 XML with layout. It opens in Camunda Modeler or [bpmn.io](https://demo.bpmn.io/).

## 3. The workflow in n8n

<p align="center"><img src="docs/images/n8n-workflow.png" alt="The n8n workflow canvas after a successful run with a hot lead" width="100%"></p>

| Step | n8n node | What it does |
|---|---|---|
| 1 | Webhook | Receives the lead as JSON (`POST /lead-intake`) |
| 2 | Code: *Validate & normalize* | Trims text, lowercases the email, checks name, email format and company |
| 3 | IF: *Is lead valid?* | Invalid leads get an HTTP 400 listing every problem |
| 4 | Code: *Score lead* | Scores 0-100 and keeps the reasons behind the score |
| 5 | Switch: *Route by tier* | Hot (70+), Warm (40-69), Cold (under 40) |
| 6 | Set: action nodes | Adds the next action and its owner (placeholders for Slack, email, CRM) |
| 7 | Respond to Webhook | Sends the result back to the form right away |

### Scoring rules

| Signal | Points |
|---|---|
| Budget | $5k+ = 40 · $1k-5k = 25 · under $1k = 10 |
| Company size | 50+ people = 25 · 10-49 = 15 · under 10 = 5 |
| Timeline | ASAP = 25 · this month = 20 · this quarter = 12 · later = 3 |
| Source | referral = 10 · LinkedIn = 6 |

The score and its reasons are visible inside n8n for every lead:

<p align="center"><img src="docs/images/n8n-score-node.png" alt="The Score lead node in n8n showing input, code and output with score 100 and tier hot" width="100%"></p>

## 4. Tested twice

The same four sample leads were run through the scoring logic in Node.js, then sent to the live webhook on n8n Cloud.

<p align="center"><img src="docs/images/test-results.png" alt="Test results: 4 of 4 unit tests passing and 4 of 4 n8n executions succeeding" width="100%"></p>

---

## Try it yourself

**1. Import the workflow.** In n8n, open a new workflow, then *⋯ → Import from file* and pick [`workflow/lead-intake-workflow.json`](workflow/lead-intake-workflow.json).

**2. Send a test lead.** Click *Execute workflow*, then post to the test URL n8n shows you:

```bash
curl -X POST "https://YOUR-N8N-DOMAIN/webhook-test/lead-intake" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Sarah Mensah",
    "email": "sarah@acme-logistics.com",
    "company": "Acme Logistics",
    "company_size": 120,
    "budget_usd": 8000,
    "timeline": "ASAP",
    "source": "referral"
  }'
```

Response (excerpt):

```json
{
  "status": "accepted",
  "score": 100,
  "tier": "hot",
  "next_action": "Call within 1 hour; alert posted to sales channel",
  "owner": "sales",
  "reasons": ["budget >= $5k", "50+ employees", "timeline: asap", "referral"]
}
```

**3. Run the logic tests** (Node.js 18+):

```bash
npm test
```

## Going live

| Placeholder node | Replace with |
|---|---|
| Hot: alert sales | Slack or Microsoft Teams message, plus a task in the CRM |
| Warm: nurture sequence | Add the contact to a Brevo, Mailchimp or HubSpot sequence |
| Cold: archive | Append a row to Google Sheets or create a CRM contact |

Then publish the workflow and point the form at the production webhook URL.

## Repository structure

```
├── demo-agences-immobilieres/            # French demo for real estate agencies (scoring + tests)
├── workflow/lead-intake-workflow.json   # n8n workflow, the exact version tested on n8n Cloud
├── src/validate.js                      # code of the "Validate & normalize" node
├── src/score.js                         # code of the "Score lead" node
├── tests/                               # sample leads and the Node.js test runner
├── bpmn/lead-intake-to-be.bpmn          # BPMN 2.0 source of the to-be process
├── scripts/                             # rebuild the workflow, BPMN files and visuals
└── docs/                                # images and the HTML/SVG they are rendered from
```

## About

I'm **Imdad Alara**, a process automation and data freelancer. I map business processes in BPMN, automate them with n8n, Make, Zapier or Python, and measure the result with dashboards.

[Upwork](https://www.upwork.com/freelancers/~01a9c7c96702c751bf) · [LinkedIn](https://www.linkedin.com/in/imdad-alara-530a97380)
