# Moa Hermes Skills

Public Hermes skill bundles for connecting Hermes Agent to Moa Metal systems.

## Available Skills

- `moa-erp`: Read Moa ERP data, manage goals, and perform approved ERP write actions through the Hermes API, including clients, purchases, sales, payments, inventory adjustments, exchange rates, and spot prices.

## Install

Add this repository as a Hermes skill tap:

```bash
hermes skills tap add charlie115/moa-hermes-skills
hermes skills install charlie115/moa-hermes-skills/moa-erp --now
```

Or install the skill directly from the repository path:

```bash
hermes skills install charlie115/moa-hermes-skills/skills/moa-erp --now
```

## Required Environment Variables

The `moa-erp` skill requires:

```bash
export HERMES_ERP_BASE_URL="https://your-erp.example.com"
export HERMES_ERP_API_KEY="hermes_live_..."
```

Generate the API key from the Moa ERP admin Hermes claim flow. Never commit the API key to this repository.
