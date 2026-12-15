# Access

Human login posts role and password to /login. The signed HTTP-only SameSite Strict cookie lasts six hours with renewal during activity. Sign out clears it. Use HTTPS=1 over TLS.

| Permission | Admin | Manager | Analyst |
|---|---|---|---|
| Read and export | Yes | Yes | Yes |
| Create, edit, import | Yes | Yes | No |
| Delete, download project | Yes | No | No |

POST /agent/login accepts JSON with a key field. READER and WRITER are separate random credentials. Send the returned signed token as Authorization Bearer for one hour. Both can read inventory and sales. Only WRITER can PATCH /agent/inventory with {"sku":"DEMO1","stock":18} or use set_stock over MCP. All MCP requests require the token. Replace the sample header value in your private client config after login. Rotating SECRET_KEY invalidates all tokens and cookies on restart. These shared demo roles are for assessment data only.
