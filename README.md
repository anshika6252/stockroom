# Stockroom

An admin-only inventory service with a browser dashboard, command templates, Excel and CSV transfers, agent JSON and Streamable HTTP MCP. Built with Flask, SQLite, openpyxl, the Python MCP SDK, Starlette and Uvicorn. No paid services required.

## Run locally

Extract the entire ZIP. Install Python 3.12 with the Python launcher. On Windows double-click Start-Windows.bat. Alternatively, in this directory run the following.

    python -m venv .venv
    # Windows PowerShell
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe run.py

On macOS or Linux use python3 for venv creation and .venv/bin/python for the next two commands. Keep the terminal open. The single process serves all three interfaces.

Open http://127.0.0.1:3000 and select Admin. The first launch creates a private .env file beside run.py. Open it in a text editor and copy the value after ADMIN=. The other accounts have their own passwords. Never share SECRET_KEY or commit .env. Local passwords differ from any preview credentials.

## Test drive

The initial catalog uses the first 100 product listings from https://www.allbirds.com/products.json?limit=100 with first variant prices in USD and remote image URLs. Quantities and cumulative sales are synthetic. Revenue uses current prices. Sales and stock are independent fields. No order history is implied.

Use Files to export a backup. Import sample-data/upload.xlsx or upload.csv. Matching SKUs are replaced. Header names are sku, name, price, stock, sold. Use whole nonnegative quantities. Enter each command separately.

    Add TEST1 "Trail shoe" price 95 stock 12
    Show TEST1
    Set TEST1 stock to 24
    Sales dashboard
    Inventory dashboard
    Show low stock
    Download sales xlsx
    Upload inventory
    Delete TEST1

Commands use fixed patterns. Changes use the same authorized routes as the editor. Use a fresh view before edits to avoid overwriting concurrent changes.

## Agent and MCP quick start

Use the Agents console with READER from .env or run these Bash commands from the project folder with a generated .env.

    BASE=http://127.0.0.1:3000
    KEY=$(grep '^READER=' .env | cut -d= -f2)
    TOKEN=$(curl -fsS "$BASE/agent/login" -H 'Content-Type: application/json' -d "{\"key\":\"$KEY\"}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')
    curl -fsS "$BASE/agent/inventory?sku=DEMO1" -H "Authorization: Bearer $TOKEN"
    curl -fsS "$BASE/mcp" -H "Authorization: Bearer $TOKEN" -H 'Accept: application/json, text/event-stream' -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"inventory","arguments":{"sku":"DEMO1"}}}'

Import the example first for DEMO1. Other resources include /agent/catalog, /agent/sales and /agent/admin. See docs for permissions and provisioning.

## Hosting

No public deployment is included. On a Python host install requirements.txt and run python run.py with HOST=0.0.0.0, HTTPS=1 and DATABASE on a persistent writable volume. Supply stable private values for all six secrets via the host's environment. Use a single instance, a TLS proxy with login rate limits and regular database backups. Use fresh credentials for evaluation. Set the public base URL here after deployment and verify /, /agent/login and /mcp. Source and video buttons require FILES pointing to a directory containing Stockroom.zip and Demo.mp4. The source archive excludes the video and live database.
