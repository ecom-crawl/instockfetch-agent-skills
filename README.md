# InStockFetch agent skills

Installable skills for Target product, price, and store stock research through [InStockFetch](https://instockfetch.com). Includes MCP-first guidance and a standard-library Python REST fallback. InStockFetch is independent and is not affiliated with Target Corporation.

## Install

```bash
npx skills add ecom-crawl/instockfetch-agent-skills
```

In Codex, ask the built-in installer to install `target-data` from this repository. You can also copy `skills/target-data` into your project's `.agents/skills/` directory.

## Configure

Connect [InStockFetch MCP](https://github.com/ecom-crawl/instockfetch-mcp) or export `INSTOCKFETCH_API_KEY` and run:

```bash
python3 skills/target-data/scripts/instockfetch_api.py stock --tcin 1006979448 --zip 55403 --limit 5
```

A successful request costs one unit. The helper makes one request, validates input limits, sends credentials only to InStockFetch, and rejects redirects. It does not install itself globally or alter your agent configuration.

## Validate

```bash
npm test
npm run test:live
```

[Documentation](https://instockfetch.com/docs) · [Examples](https://github.com/ecom-crawl/instockfetch-api-examples) · [MIT](LICENSE)
