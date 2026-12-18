/* =====================================================================
   AI PRODUCT MANAGER MISSION MAP  ·  PAGE SETTINGS
   Sources: Dhaval's AI PM Roadmap, the Codebasics live AI Product Manager
   Bootcamp curriculum, and the AI PM job pulse.
   Learning blocks and missions come from content/mission-map.yaml
   (built into the page at build time, and synced from GitHub when online).
   ===================================================================== */
const CONFIG = {
  version:'2026.12.18',
  updatedLabel:'18 Dec 2026',
  // Mission kits live in this repo under missions/.
  repoBase:'https://github.com/codebasics/ai-pm-mission-map/tree/main/missions/',
  discord:'https://discord.gg/r42Kbuk',
  bootcamp:'https://codebasics.io/live-bootcamp/ai-product-manager-bootcamp',
  hashtag:'#CodebasicsMissionMap',
  skillsUrl:'https://github.com/codebasics/ai-pm-mission-map/tree/main/skills',
  pulseUrl:'https://raw.githubusercontent.com/codebasics/ai-pm-mission-map/main/data/job-pulse.json',
  jobsUrl:'https://github.com/codebasics/ai-pm-mission-map/blob/main/data/ai-pm-jobs.csv',
  repoUrl:'https://github.com/codebasics/ai-pm-mission-map',
  contentUrl:'https://raw.githubusercontent.com/codebasics/ai-pm-mission-map/main/content/mission-map.json'
};

/* Industries for the case pack. One company problem runs through all 4 missions.
   Fields fill the {placeholders} in mission text: co, users, workflow, docs, ticket, kpi. */
const DOMAINS = {
  retail: {label:'Retail & E-commerce', co:'AtliQ Mart', users:'customer support agents', workflow:'handling return and refund requests', docs:'return, refund and delivery policies', ticket:'order complaints', kpi:'first-contact resolution'},
  finance:{label:'Banking & Finance', co:'AtliQ Bank', users:'small-business loan officers', workflow:'reviewing loan applications', docs:'credit policy and KYC documents', ticket:'loan application cases', kpi:'time to a loan decision'},
  health: {label:'Healthcare & Insurance', co:'AtliQ Health', users:'claims processors', workflow:'checking insurance claims against policy rules', docs:'insurance policy and claims SOPs', ticket:'insurance claims', kpi:'claim turnaround time'},
  food:   {label:'Food Delivery', co:'AtliQ Eats', users:'restaurant partner managers', workflow:'onboarding new restaurants and handling their escalations', docs:'partner onboarding and payout policies', ticket:'partner escalations', kpi:'time for a restaurant to go live'},
  hr:     {label:'HR & People', co:'AtliQ Technologies', users:'HR business partners', workflow:'answering employee policy questions', docs:'HR policies and the employee handbook', ticket:'HR helpdesk tickets', kpi:'helpdesk resolution time'},
  mfg:    {label:'Manufacturing', co:'AtliQ Hardware', users:'maintenance engineers', workflow:'diagnosing machine breakdowns', docs:'equipment manuals and maintenance SOPs', ticket:'maintenance work orders', kpi:'mean time to repair'}
};

/* Skills learners rate in Customize. Blocks and video chapters point at these keys. */
const SKILLS = {
  pm:{name:'Product management (PRDs, roadmaps, prioritisation)'},
  research:{name:'User research and discovery'},
  data:{name:'Product metrics, SQL and A/B tests'},
  llm:{name:'LLMs, prompting and RAG'},
  agents:{name:'AI agents, MCP and automation'},
  evals:{name:'AI evals and quality'},
  proto:{name:'Vibe coding and no-code prototyping'},
  biz:{name:'Pricing, unit economics and strategy'},
  comms:{name:'Stakeholder management and storytelling'}
};

/* Phase names, filled from the content file. */
const CAMPS = {};
/* Job market pulse: share of recent AI PM job posts that require each skill.
   Built into the page from data/job-pulse.json and refreshed from GitHub. Hidden until data exists. */
let MARKET = null;
// Learning blocks and missions come from content/mission-map.yaml (built into the page at build time).
const FUND = [];
const MISSIONS = [];
