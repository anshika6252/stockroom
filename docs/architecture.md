# Request flow

```mermaid
flowchart LR
  UI[Admin browser] --> Commands[Command parser]
  UI --> Forms[Editor and spreadsheets]
  Commands --> Forms
  Forms --> Session[Flask session and role checks]
  Session --> Data[Shared inventory functions]
  Agent --> Login[Agent key exchange]
  Login --> Token[Signed bearer token]
  Token --> JSON[Agent JSON API]
  Token --> MCP[Streamable HTTP MCP tools]
  JSON --> Data
  MCP --> Data
  Data --> DB[(SQLite)]
  DB --> Data
  Data --> UI
```
