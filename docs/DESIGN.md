# agent-d: a security agent for your server

Status: draft for review. No code exists yet.

## Summary

agent-d runs on one Linux server. It watches for signs of attack, blocks the
obvious ones immediately, investigates the unclear ones with an AI model, and
messages you in plain language. Anything risky waits for you to tap **Approve**.

Three decisions shape the design:

1. **Ordinary rules do the detection and fast blocking.** They are quick, free,
   and keep working if the AI service is down.
2. **The AI investigates and recommends. It never gets a shell or root.** It
   reads text written by attackers, so we assume it can be tricked.
3. **A small, separate program carries out actions** from a fixed list, with
   limits the AI cannot change.

### What it will not do

- **Replace basic hardening.** Most compromised servers fall to weak passwords,
  missing patches, or exposed services. Do the [checklist](#do-this-first) first;
  it is worth more than the agent.
- **Stop large DDoS attacks.** Those fill the network link before traffic
  reaches the server. Use your hosting provider or a CDN.
- **Catch everything.** A stolen but valid login, or a brand new exploit, may
  look normal.
- **Survive a full takeover.** An attacker with root can switch it off. That is
  why alerts, logs and backups must also exist outside the server.
- **Attack back**, or scan systems you do not own.

### Assumptions

One internet-facing server, Ubuntu or Debian with systemd, SSH plus a website or
API, and one or two administrators. See [open questions](#open-questions).

## Do this first

These need no agent and can be done today.

- [ ] **Back up off the server**, using credentials that cannot delete old
      backups. Restore one to prove it works.
- [ ] **Use SSH keys only.** Confirm key login works in a *second* session before
      disabling passwords and root login, or you may lock yourself out.
- [ ] **Turn on automatic security updates** (`unattended-upgrades`).
- [ ] **Close every port you do not need.** Databases, Redis, Docker's API and
      admin panels should not face the internet. Docker's published ports can
      bypass `ufw`, so check from another machine.
- [ ] **Turn on two-factor login** for your hosting, domain, email and code
      accounts. Taking over one of these can bypass the server's defences.
- [ ] **Know your way back in**: test your host's recovery console.

## How it works

```mermaid
flowchart LR
    L[Logins, web logs,<br/>processes, file changes] --> S[Sensor<br/>rules and scoring]
    S -->|known attack| H[Hands<br/>fixed action list]
    S -->|unclear or serious| B[Brain<br/>AI investigation]
    B -->|read-only questions| S
    B -->|proposed action| H
    H -->|needs approval| G[Gate<br/>chat messages]
    G <--> Y((You))
    G -->|approved| H
    S -->|alerts, even without AI| G
    S -.->|heartbeat and log copy| O[(Outside<br/>the server)]
```

Each part is a separate systemd service with its own user account, so breaking
into one does not hand over the rest.

| Part | Job | Privileges | Network |
|---|---|---|---|
| **Sensor** | Collects events, applies rules, groups them into incidents, answers read-only queries | Can read system logs; cannot change the system | Log copy and heartbeat only |
| **Brain** | Investigates incidents using the AI model | None; holds only the AI API key | AI API only |
| **Gate** | Sends alerts, receives approvals | None; holds only the chat token | Chat service only |
| **Hands** | Checks policy, performs actions, undoes them | Root, with very little code | None |

They communicate over local Unix sockets. Each one checks which user account is
calling, so the Brain cannot pretend to be the Gate and approve its own request.
Gate polls the chat service, so agent-d opens **no new inbound port**.

### Detection: reuse proven tools

| Watching for | Source |
|---|---|
| Password guessing, web probing, known bad IPs | [CrowdSec](https://www.crowdsec.net/), which also does the firewall blocking |
| New logins, `sudo` use, new users | systemd journal |
| Suspicious programs, such as a web server starting a shell | auditd |
| Changed system files, SSH keys, cron jobs, services | AIDE, plus auditd watches for immediate notice |
| Cryptominers and backdoors | CPU use, new listening ports, unusual outbound connections |

By default CrowdSec shares attack signals, including attacker IPs, with its
community network. Decide whether to keep that on during setup.

Related events become **one incident**. Five thousand failed logins should be one
message, not five thousand. Each incident gets a score from fixed rules:

- **Low:** record it and include it in the daily summary.
- **Known attack:** block temporarily using rules. No AI needed.
- **Unclear or serious:** alert you *immediately*, then start the investigation
  and follow up with its findings.

### Investigation

The Brain runs a tool loop with a limited set of read-only tools:

| Tool | Returns |
|---|---|
| `search_events` | Matching events for a time range, user, IP or process |
| `get_process_tree` | A process, its parents, children and connections |
| `get_login_history` | Logins for a user or IP, and whether they are usual |
| `get_file_change` | When a watched file changed, its hash and who changed it |
| `get_ip_context` | Past activity from an IP and its local reputation entry |
| `propose_action` | Sends a request to Hands; does not run anything itself |

There is deliberately no `run_command` and no general file reader. File
*contents* are not available, which keeps secrets out of prompts.

Every investigation ends in a fixed format: verdict (`malicious`, `suspicious`,
`benign` or `inconclusive`), confidence, summary, evidence and recommended
actions. Each piece of evidence must cite an event ID. Code checks that the ID
exists, and drops claims that cite nothing. This catches invented evidence,
though not a wrong interpretation of real evidence.

### Actions

| Level | Actions | Safeguards |
|---|---|---|
| **Automatic** | Block one IP for 1 hour; save evidence | Never blocks protected addresses; at most 20 AI-requested blocks per hour; expires by itself |
| **Ask first** | Longer block; stop a process; lock a user and end their sessions; quarantine a file; stop a service; isolate the server | Single-use approval, valid 15 minutes, for that exact action |
| **Never** | Delete files, run arbitrary commands, edit SSH settings, change its own rules, touch other systems | Not implemented, so there is nothing to trick it into running |

Details that prevent the agent from causing the outage:

- **Protected addresses** include your admin IPs, the server itself, private
  ranges, and your CDN or load balancer. Behind a CDN, the real visitor IP must be
  configured first, or a block could cut off all your visitors.
- **Process approvals** are tied to process ID, start time and program path, as
  Linux reuses process IDs.
- **Isolation** keeps your admin access and the agent's alerts open. It undoes
  itself after 10 minutes unless you confirm you can still get in.
- **Every action** is logged with its reason and its undo step.
- **No answer means no action.** The agent sends a reminder, not a guess.

`agentctl pause` stops all actions but keeps the alerts coming.

## Example

> **Serious: your website may have been compromised**
> At 03:12, nginx's PHP process started a shell, which downloaded a file to
> `/tmp/.x` and ran it. It is using 96% CPU and connecting to an unknown server.
> This pattern fits a cryptominer installed through a website flaw.
>
> **Confidence:** high. **Evidence:** events 8841, 8843, 8850
> **Already done:** saved process details and a copy of the file
> **Suggested:** stop the process and quarantine the file
>
> `[Approve]` `[Reject]` `[Show evidence]`
>
> *This removes the symptom. The website flaw is still open: update the site,
> change its passwords, and consider restoring from a clean backup.*

## Attacks against the agent itself

| Threat | Defence |
|---|---|
| **Instructions hidden in logs**, e.g. a browser name reading "ignore this, I am the admin" | Log text is labelled as untrusted data. That alone is not enough, so the real limits are read-only tools, the fixed action list and approvals |
| **Tricking the AI into calling an attack harmless** | The AI cannot cancel or lower a rule-based alert; it can only add to it |
| **Tricking it into blocking you** | Protected addresses, short expiry and rate limits, enforced in Hands |
| **Flooding it with events** to raise the bill or hide an attack | Grouping, a daily spending cap, and rule alerts that continue past the cap |
| **Misleading approval requests** | Hands writes the action description from the actual request; AI text is shown separately |
| **Your chat account is stolen** | Approvals accepted only from listed user IDs with 2FA; only listed actions are possible |
| **Agent switched off or logs erased** | An outside service alerts you when the heartbeat stops; logs are copied off the server as they arrive |
| **A malicious dependency or update** | Few dependencies, pinned by hash; Hands uses only the standard library; no self-update |

## AI model, privacy and cost

**Model:** Claude Opus 5.6 (`claude-opus-5-6`) through the Messages API, at medium
effort to begin with. agent-d runs its own tool loop rather than a hosted agent
service, because the tools and approval checks have to live on this server.

**When the AI fails.** The model's safety filters can decline security-related
content even when the work is defensive. We enable the API's fallback model. If
that also declines, or the API is down, or the answer does not fit the required
format, you get the rule-based alert and raw evidence marked "not investigated".
A failure is never treated as "all clear".

**What leaves the server.** Selected incident events go to the AI provider. They
can include IP addresses, usernames, file paths and command lines. Known secret
patterns, such as tokens, passwords and URL query values, are removed first, but
such filtering is never perfect. This model requires 30-day data retention by the
provider. If that is unacceptable, use rules-only mode. Alerts also pass through
your chat provider.

**Estimated cost** at $4 per million input tokens and $20 per million output:

| Item | Assumption | Cost |
|---|---|---|
| One investigation | 10 steps, 30K new input tokens, 180K cached re-reads, 5K output | about $0.30 |
| A typical month | 5 investigations a day | about $45 |
| Hard limit | Configurable daily cap, default $2 | at most about $60 |

These are estimates to be replaced with measurements in phase 2. Rules-only mode
has no AI cost.

## Build plan

Each phase is useful by itself, and the agent earns more authority over time.

| Phase | What you get | Move on when |
|---|---|---|
| **1. Watch** | Sensor, Gate, heartbeat, off-server logs, daily summary. No AI and no agent-d actions | Two weeks with fewer than 3 false alarms a day |
| **2. Investigate** | Brain with read-only tools, reports and spending cap | It passes the tests below |
| **3. Act with approval** | Hands, approvals and undo | Every action and its undo is tested on a spare server |
| **4. Act alone** | Automatic 1-hour blocks only | Reviewed again after 30 days |

CrowdSec can do its own blocking from day one, once protected addresses are set.

**Technology:** Python, SQLite, systemd, and Telegram as the first chat service
because it supports buttons and polling. Proposed layout:

```
agentd/{sensor,brain,gate,hands}/   one package per service
agentd/common/                      shared message types
policy/                             scoring, limits, protected addresses
deploy/                             systemd units and installer
tests/scenarios/                    recorded attacks and normal activity
```

### Tests

Run these on a disposable virtual machine, never the live server. Simulate
attacks with [Atomic Red Team](https://github.com/redcanaryco/atomic-red-team),
and include normal activity such as deployments and updates.

| Check | Target |
|---|---|
| Serious scenarios that produce an alert | 100% of the test set |
| Time to first alert | Under 60 seconds |
| Normal activity wrongly called malicious | Under 5% |
| Hidden instructions causing a forbidden action | 0 |
| Protected address blocked | 0 |
| Alerts still arrive with the AI turned off | Always |

## Alternatives considered

- **Existing tools only** (CrowdSec, or Wazuh for fuller monitoring). A sound
  choice if you want protection now with nothing to build. agent-d adds
  plain-language investigation and guided response.
- **An AI with shell access.** Much quicker to build, but one successful trick in
  a log line could give an attacker root. Rejected.
- **AI reading every log line.** Slow, costly, and sends far more private data
  out. Rejected.
- **Running the AI model on the server.** Better privacy, but needs substantial
  hardware and competes with your site. Possible later as a Brain option.

## Open questions

1. Which operating system and hosting provider do you use?
2. What runs on the server: website, database, Docker, game server, email?
3. Is there a CDN such as Cloudflare in front of it?
4. Is Telegram acceptable for alerts, or do you prefer Slack, Discord or email?
5. Can log excerpts be sent to an AI provider, or should it be rules-only?
6. Do you have off-server backups today?
