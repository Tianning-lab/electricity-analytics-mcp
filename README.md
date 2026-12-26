# NWCA Electricity Analytics MCP

11 MCP tools for historical US and European industrial electricity prices, explicit savings scenarios, and US generation/storage interconnection evidence. The hosted API has 10 analytics/metadata endpoints plus a free capability catalog.

**Price:** USD 0.01 per successful data request. Metadata and failed analytics requests consume no Analytics units. RapidAPI's platform bandwidth fees and quotas may additionally apply. The MIT license covers this connector's code; hosted API usage is billed separately.

## Connect an agent

Remote Streamable HTTP MCP: **https://api.nwc-advisory.com/electricity/mcp**

Metadata tools require no credentials. For the six paid tools, subscribe at https://rapidapi.com/NWCA/api/us-and-european-electricity-analytics and configure the MCP connection's `X-RapidAPI-Key` header with your own key. Never include keys in prompts or committed files. Client support for custom headers varies.

For stdio clients, install `pip install -r requirements.txt` and configure:

```json
{"mcpServers":{"nwca-electricity":{"command":"python","args":["/absolute/path/to/server.py"],"env":{"RAPIDAPI_KEY":"YOUR_SUBSCRIBED_KEY"}}}}
```

Docker: `docker build -t nwca-electricity-mcp .` then `docker run --rm -i -e RAPIDAPI_KEY nwca-electricity-mcp`. Keep the actual key in your local environment or secret manager.

## First useful task

Ask your agent: "Inspect electricity freshness, then discover the EIA industrial price series for Texas. With my approval for one $0.01 call, get annual prices from 2020 through 2025. Preserve the source dates and units."

1. Call `inspect_electricity_freshness` with `{}` (free).
2. Call `discover_refreshable_electricity_series` with `{}` (free).
3. Call `query_electricity_price_history` with:

```json
{"request":{"provider":"eia","geography":"TX","band":"IND","tax":"source_sector_average","start_period":"2020","end_period":"2025"}}
```

Each successful third-step call costs $0.01. Do not automatically retry payment, authentication, quota or ambiguous network failures.

## Operations

All HTTP paths below are relative to `/electricity`.

| HTTP | Path | Purpose | Analytics fee |
|---|---|---|---|
| GET | `/freshness` | Collector status, retrieval dates and observation vintages | Free |
| GET | `/datasets` | Refreshable price series, units, bands and tax bases | Free |
| GET | `/data-catalog` | Frozen dataset definitions and coverage | Free |
| GET | `/research-coverage` | Original Eurostat snapshot coverage | Free |
| POST | `/prices/history` | Explicit EIA or Eurostat historical series | $0.01 |
| POST | `/prices/compare` | Same-basis EU industrial price comparison | $0.01 |
| POST | `/scenario` | Savings and break-even under caller assumptions | $0.01 |
| POST | `/dataset-prices/compare` | Comparison within a frozen US or EU dataset | $0.01 |
| POST | `/us/state-context` | State prices and generator queue context | $0.01 |
| POST | `/us/queue-profile` | Historical generator queue statistics | $0.01 |

`analytics_capabilities` is an additional free MCP tool describing all operations. Exact tool argument schemas are in [tools.json](tools.json). [HTTP documentation](https://api.nwc-advisory.com/electricity/docs) and [OpenAPI](https://api.nwc-advisory.com/electricity/openapi.json).

Import [postman.collection.json](postman.collection.json) for all 10 HTTP operations. Free metadata calls use the direct origin; data calls use your `rapidApiKey` variable through RapidAPI. The published collection contains no keys.

## Pay with USDC over x402

All six POST data operations also accept **0.01 USDC on Base** through `https://api.nwc-advisory.com/agent-payments/electricity` followed by the same operation path. For example, POST `/prices/history` with the inner request object above. An x402 client handles the HTTP 402 quote and payment authorization. Confirm the network, recipient and 0.01 USDC amount before paying. The receiver is `0x702De5cee7c252186Dc4272400DEa7E809B98Ecb`; Base chain ID is 8453. Metadata remains free at the direct `/electricity` origin.

Find the six resources through Coinbase [Agentic Market](https://agentic.market) or its merchant discovery API. The Official MCP Registry also publishes `com.nwc-advisory.api/electricity-analytics`. Listings and setup test transactions do not imply customer adoption.

## Interpretation and sources

US EIA prices are annual USD/MWh; European Eurostat prices are semester EUR/MWh with explicit consumption bands and tax bases. No FX conversion or mixed-period ranking is implied. Retrieval freshness does not mean real-time market prices. Original YTD and queue snapshots retain their own vintages; only refreshable series update automatically. Savings are assumptions, not guarantees. Generation/storage queue evidence does not predict data-centre load connection times.

Sources: US Energy Information Administration; Eurostat `nrg_pc_205`; Lawrence Berkeley National Laboratory and GridTracker, *Queued Up*, CC BY 4.0. NWCA performs conversions and derived calculations. Preserve response-level provenance, missing values and exclusions.
