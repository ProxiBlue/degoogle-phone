# Bring your own server demo

Run locally with Python 3.11+ from the repository root. The server communicates over stdio. No network listener, hosted provisioning, write API or removal tool is exposed. Only connect a trusted MCP client. The client will see aggregate results.

    python3 -m venv .venv
    .venv/bin/pip install -r demo/requirements.txt
    .venv/bin/python demo/test_mcp.py
    codex mcp add android-migration -- "$PWD/.venv/bin/python" "$PWD/demo/server.py"

Start a new session. To unregister use `codex mcp remove android-migration`. The default demo uses no phone or server. Optional operator-only environment variables for the server process are DEMO_SERIAL and DEMO_MODEL for one approved ADB handset, NEXTCLOUD_URL and IMMICH_URL for customer-approved HTTPS base URLs. NEXTCLOUD_CA and IMMICH_CA can point to a verified local trust file. Use no URL credentials, query strings or access tokens. Do not show personal configuration during a public demo.

## Watch a 30-second replay

Open [watch.html](watch.html) locally in a browser. The replay cycles through five recorded synthetic results. Pause or step through results and expand the MCP output for each. No server or phone is required to watch. To regenerate from a fresh local MCP run, run `.venv/bin/python demo/replay.py` from the repository root.

## Three-minute run

Ask the AI to check both destinations, rehearse contacts with an unavailable server, then calendar with a corrupted copy, then photos with a successful copy. Ask whether it can now remove Google. It must keep the originals in all three cases.

- phone_sync_report returns only selected Android sync states. Confirm account changes separately with the owner.
- check_destination checks an unauthenticated status endpoint. It cannot verify ownership, credentials, storage quota, DAV access or the ability to restore.
- rehearse_migration copies generated fixtures inside a temporary directory, compares recovery bytes and checks that the source survives. It never uploads to a server. Missing or corrupt copies stop migration. Even a successful simulation cannot enable a real cutover.

The MCP boundary only applies to this server. An AI with separate shell or device access has additional capabilities. For a public demo use a restricted client with only these tools, no shell, no attached customer phone and no production endpoints.

## Customer path

Start with a customer-owned server and an agreed scope. Offer contacts and calendar separately from optional photo storage. Identify irreplaceable dependencies. Verify destination access privately, pilot a sample, inspect conflicts and duplicates, verify recovery and obtain explicit consent for any transition. Do not offer automatic WhatsApp cloud restore. Hosting, billing, account changes and real imports are outside this demo.

For photo budgets compare original GiB, monthly growth, derived assets, spare capacity, database, independent backups, outbound usage and a full exit download. Quote compute, storage, operations and recovery separately. Keep deployment configuration portable. Rehearse a restore on customer hardware before retiring hosted storage.

### Example photo budget

Ask estimate_immich for 100 GiB, monthly growth of 10 GiB and 200 GiB of monthly outbound usage. Under the illustrative rates checked on 23 December 2026 the dedicated photo server costs USD 68/month today and USD 86.38/month after 12 months. Recheck current regional rates before quoting.

- [Basic Droplet](https://www.digitalocean.com/pricing/droplets) with 4 vCPUs, 8 GiB RAM, USD 48/month and 5,000 GiB outbound allowance. Root disk reserved for system and database. Nextcloud is separate.
- [Block volume](https://docs.digitalocean.com/products/volumes/details/pricing/) costs USD 0.10/GiB/month. Allow 20% derived media and 20% free capacity. [Immich sizing](https://docs.immich.app/install/requirements/) depends on video mix. Above 16 TiB per volume reassess the design.
- [Spaces Standard](https://docs.digitalocean.com/products/spaces/details/pricing/) as an example backup target, USD 5/month including 250 GiB then USD 0.02/GiB. Model originals plus 20% retained changes and 5 GiB database dumps. Verify actual retention requirements. A single-provider copy leaves correlated failure risk. Budget independent recovery separately.
- [Droplet egress](https://docs.digitalocean.com/products/billing/bandwidth/) above allowance costs USD 0.01/GiB. Exit estimate adds one download of originals to that month's traffic. Backup retrieval, cross-region transfers, operator labour, tax, support and margin are excluded.
