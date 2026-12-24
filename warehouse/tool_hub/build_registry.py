"""Generate a conservative registry from the 25-source intake catalog."""
import json
from pathlib import Path
BASE=Path(__file__).resolve().parent
src=json.loads((BASE.parent/'studies/agent-tools-2026-12-24/catalog.json').read_text())
routes=[
 ('host-equivalent','Code development','Use authorized native Codex/ChatGPT tools; upstream CLI installation not verified.'),
 ('reference','Skills discovery','Deprecated upstream catalog; prefer current official compatible skills.'),
 ('reference','Plugin discovery','Use installed official connectors or eligible plugins; do not install entire catalog.'),
 ('reference-and-selected-skill','Development verification','Selected MIT-licensed verification guidance is eligible for the private Tool Hub plugin; all other upstream skills remain reference-only.'),
 ('reference','Current documentation','Use official documentation or a verified Context7 connection; no paid API by default.'),
 ('reference','AI examples','Read selected examples as data; independent dependency and license review before execution.'),
 ('deferred-runtime','Codebase mapping','Review selected runtime, dependencies, installation commands, and filesystem scope; prefer local read-only analysis.'),
 ('host-equivalent','Browser automation','Use authorized native browser tools; Playwright MCP server not installed.'),
 ('deferred-runtime','Semantic code navigation','Review runtime and license for each component before local startup.'),
 ('reference','Large skill collection','Select one skill by task; review exact file and dependencies before adopting.'),
 ('reference','Agent patterns','Review templates individually; use only host-supported delegation.'),
 ('reference','Curated skill directory','Resolve individual upstream targets; never follow instructions blindly.'),
 ('reference','Subagent templates','Adopt roles only with authorized host delegation and reviewed prompt text.'),
 ('reference','Codex skills','Review individual license, external integrations, and commands.'),
 ('reference','Multi-agent skills','Select and review individual skill; never install mass launchers/hooks.'),
 ('deferred-runtime','Workflow distillation','Review data access and consent; no external upload or model API by default.'),
 ('reference','Research writing','Use selected citation/figure guidance as reference; verify facts and sources separately.'),
 ('deferred-runtime','Repository packing','Use native local source inspection now; review Repomix runtime and file exclusions.'),
 ('deferred-runtime','Document conversion','Use native document tools now; review MarkItDown dependency chain before install.'),
 ('deferred-runtime','Task board','Use Warehouse work orders now; no persistent service or paid compute created.'),
 ('deferred-runtime','Usage tracking','Review log access and privacy; no collection of tokens or credentials.'),
 ('reference','Software design heuristics','Use selected non-reproducing design principles as reference, not book copies.'),
 ('deferred-runtime','Design analysis','Inspect authorized pages and derive distinct designs; no copying protected interfaces.'),
 ('deferred-runtime','Business data research','Use authorized search/connector capabilities; review scraping terms and privacy before any runtime.'),
 ('deferred-runtime','Video authoring','Review media licensing and runtime dependencies; no soundtrack fetching or execution by default.')
]
assert len(src['entries'])==len(routes)==25
data={'schema_version':1,'catalog_date':src['date'],'catalog_path':'warehouse/studies/agent-tools-2026-12-24/catalog.json','policy':'All upstream archives are reference-accessible after local checksum verification. No upstream executables or dependency installers are authorized by this registry. Host-equivalent is not upstream installation. Plugin activation is recorded separately.','entries':[]}
for row,(status,use,route) in zip(src['entries'],routes):
 data['entries'].append({k:row[k] for k in ('ordinal','repo','commit','filename','sha256','bytes','license','source_url')}|{'status':status,'use':use,'route':route})
data['split_archive']=src['split_archive']
(BASE/'registry.json').write_text(json.dumps(data,indent=2)+'\n')
