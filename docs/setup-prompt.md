# Repeatable setup workflow

From a fresh copy with Python dependencies installed, run these commands in Bash. Use a trusted Shopify-compatible brand URL with a public products.json feed. This replaces the seed CSV, so keep the original copy.

    python backend/seed.py https://www.allbirds.com
    BRAND=Allbirds DATABASE=brand-demo.db python run.py

Choose a fresh database filename per brand. Preserve those settings in .env for later runs. The seed script selects up to 100 products and creates deterministic sample quantities. For another brand change the AB identifier prefix in seed.py if desired. Use USD feeds.

Sign in as Admin, export the generated workbook and populate stock and sold with the uploaded database values, matching SKUs. Import the completed workbook using Upload inventory. Extra SKUs create rows. The dashboard, agent inventory resource and MCP inventory tool read this same database immediately. Verify one SKU in all three interfaces using the README examples. Existing databases are never reseeded on restart.
