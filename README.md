<!-- mcp-name: io.github.govconapi/govconapi -->

# GovCon API MCP server: SAM.gov, contract awards and the FAR for AI assistants

Ask Claude, ChatGPT, Cursor or your own agent about US federal contracting and get answers from the actual records: open solicitations, who won what, who is excluded, what labor rates look like, and what the FAR says.

**Try it now, no install:** [add GovCon API to Claude](https://claude.ai/directory/connectors/govconapi) and sign in with your email. The trial is free for 14 days with no card and includes every tool. [ChatGPT, Cursor and other clients](#connect) are below.

## Ask it things like

> Find DoD cybersecurity solicitations posted this month.

> Who holds the most contract dollars in NAICS 541512, and how competitive is that market?

> Which IT contracts at the VA end in the next 12 months, and who holds them now?

> Is this vendor on the SAM.gov exclusions list right now?

> What does FAR 52.219-14(c)(1) say, word for word?

## What it can reach

| Data | Source |
|---|---|
| Contract opportunities, with the text inside their attachments | SAM.gov |
| Contract awards and modifications, from October 2024 | FPDS via USAspending |
| Contract vehicles | FPDS via USAspending |
| Registered companies | SAM.gov |
| Small business profiles | SBA |
| Subawards | FFATA reports |
| Exclusions | SAM.gov |
| Labor rates | GSA CALC |
| Wage determinations | SAM.gov |
| Bid protests | GAO |
| Procurement forecasts | GSA, DHS, HHS |
| FAR, DFARS and SBA rules, quoted with citations (free, no key) | eCFR, acquisition.gov |

Records share company, contract and industry identifiers (UEI, CAGE, PIID, NAICS), so an assistant can go from a contract to the company that holds it, and on to that company's registration, other contracts, subawards and exclusions. For live record counts and the date of the newest data in each source, see [our data page](https://govconapi.com/data).

## Try the regulations without a key

```bash
curl "https://govconapi.com/api/v1/regulations/52.219-14(c)(1)"
```

Among other fields, the answer includes the paragraph and how to cite it (under `codified`, then `passages`):

```json
{
  "cite_as": "FAR 52.219-14(c)(1) (48 CFR 52.219-14(c)(1)), Limitations on Subcontracting (OCT 2022) (eCFR, as of 2026-11-25)",
  "text": "(1) Contracts that have been set aside for any of the small business concerns identified in 19.000(a)(3);"
}
```

It also returns the FAR Overhaul model text beside the codified rule, and the agencies that acquisition.gov lists with a deviation for that part of the FAR.

## Connect

**Claude, no install.** In Claude (web, desktop or mobile), connect [GovCon API from Claude's connector directory](https://claude.ai/directory/connectors/govconapi) (or add a custom connector with the address `https://mcp.govconapi.com/mcp`) and sign in with your email. Steps: [govconapi.com/mcp/tools#claude-connector](https://govconapi.com/mcp/tools#claude-connector).

**ChatGPT, no install.** In ChatGPT on the web, add a custom MCP server with the same address, authentication OAuth, and sign in with your email. Steps: [govconapi.com/mcp/tools#chatgpt](https://govconapi.com/mcp/tools#chatgpt).

**Local install,** for Claude Code, Cursor, VS Code, Zed, Claude Desktop config files and custom agents:

```bash
pipx install govconapi-mcp
```

`pipx` puts the binary somewhere Claude Desktop's sandbox can spawn it. On macOS, run `brew install pipx` and `pipx ensurepath` first. With `uv`, use `uvx --from govconapi-mcp govconapi-mcp`. Python 3.10+.

Then get a free trial key at [govconapi.com](https://govconapi.com) and put it in your client's settings.

**Claude Desktop** (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS, `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

```json
{
  "mcpServers": {
    "govconapi": {
      "command": "govconapi-mcp",
      "env": { "GOVCONAPI_KEY": "gca_your_key_here" }
    }
  }
}
```

Restart Claude. For Claude Code, Cursor, VS Code, Zed and custom Python agents, see the [install reference](https://govconapi.com/mcp/tools#install).

## The six tools

| Tool | What you ask it |
|---|---|
| `resolve` | Names to IDs: an agency to its filter value, title words to NAICS codes, a company to its UEI, a DUNS to a UEI |
| `search` | One dataset at a time: opportunities, forecasts, contracts, vehicles, subawards, recompetes, companies, entities, partners, protests, exclusions, wage determinations and more |
| `get` | One record by ID: an opportunity, contract, vehicle and its holders, recompete, company profile, vendor risk report, protests on a solicitation, wage determination, a regulation by citation |
| `market` | A NAICS market: size, competition, solicitation language, small buys, leaderboards |
| `price` | Contract value benchmarks, where a bid ranks, GSA labor rates, SCA and Davis-Bacon wage rates |
| `contact` | A company's decision-maker, or a contracting officer |

Opportunity searches return 10 notices at a time, with descriptions over 500 characters cut and marked, so the answer stays readable. `get` returns a whole notice.

Some answers need the Pro plan, and the free trial includes them all. In a local install, set `GOVCONAPI_TOOLS=all` to get a longer list of single-purpose tools instead of these six. They are listed in [TOOLS.md](https://github.com/govconapi/govconapi-mcp/blob/main/TOOLS.md).

## What it does not do

- **Federal only.** No state or local contracts.
- **Opportunities, contract awards and subawards start in October 2024** (fiscal year 2025). Contract vehicles go back further.
- **Not real-time.** Most sources update daily. Company registrations and small business profiles update monthly.
- **Source errors stay visible.** SAM.gov and FPDS contain impossible dates, $0 amounts and missing identifiers, and we pass them through as published.
- **Not the official record.** Check SAM.gov before you submit a bid.
- **Not a proposal writer or CRM.** It supplies the data.

## Plans

| Plan | Price | Limits |
|---|---|---|
| Free trial | $0, 14 days | 50 requests/day, 100 results per request, every Pro tool and field. Opportunity and award notice searches cover the last 90 days |
| Developer | $19/mo | 1,000 requests/hour |
| Pro | $39/mo | everything in Developer, plus the Pro tools and fields |

Every plan includes MCP access and the REST API.

## Troubleshooting

**`GOVCONAPI_KEY environment variable is not set`:** add it to the MCP config above and restart the client.

**`Invalid API key`:** keys start with `gca_`. You also see this when a trial has ended or a key has been replaced. Get one at [govconapi.com](https://govconapi.com).

**`Rate limit exceeded` or `Burst limit exceeded`:** the trial allows 50 requests a day and about 15 a minute. Paid plans allow 1,000 an hour and about 50 a minute.

**`requires the Pro plan`:** the tool is Pro and the key is Developer. [TOOLS.md](https://github.com/govconapi/govconapi-mcp/blob/main/TOOLS.md) marks which tools are Pro.

## Privacy Policy

Full policy: **<https://govconapi.com/privacy>**

What this server does with your data, in short:

- **Your API key.** In a local install, the server reads it from `GOVCONAPI_KEY`, sends it only to `https://govconapi.com`, and does not write it to disk. With the hosted connector you sign in with your email and a one-time code, your AI client holds a sign-in token, and our server looks up your key for each call.
- **Your tool calls** become ordinary GovCon API requests. We log the time, endpoint, query parameters, response status and time, your account's email and plan, the IP address and the client name. We use the log to investigate abuse, answer support requests, and test and improve the API. It is not deleted on a schedule. Email <support@govconapi.com> to have your entries deleted or anonymized.
- **We do not receive your conversation.** Only the parameters of each tool call reach us, and the request log does not record what a response contained.
- **We do not sell your data.**
- **The data returned is public US federal procurement data**, from the sources listed above.

## Links

- API reference: <https://govconapi.com/api-guide>
- Tool reference: <https://govconapi.com/mcp/tools>
- Live coverage and freshness: <https://govconapi.com/api/v1/status>
- Machine-readable docs: <https://govconapi.com/llms.txt> and <https://govconapi.com/openapi.json>
- Privacy: <https://govconapi.com/privacy> · Terms: <https://govconapi.com/terms>
- Support: <support@govconapi.com>

MIT licensed. All data comes from public federal sources. Not affiliated with any government agency.
