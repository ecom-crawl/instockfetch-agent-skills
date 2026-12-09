# Operations

| Operation | REST | MCP | Required input |
| --- | --- | --- | --- |
| Search | GET /v1/search | search_target_products | q |
| Category | GET /v1/category | browse_target_category | category_id |
| Product | GET /v1/product/{tcin} | get_target_product | tcin (digits) |
| Store stock | GET /v1/availability/{tcin} | check_target_store_stock | tcin, zip |
| Reviews | GET /v1/reviews/{tcin} | get_target_product_reviews | tcin |
| Stores | GET /v1/stores | find_target_stores | zip |
| Questions | GET /v1/questions/{tcin} | REST only | tcin |
| Category tree | GET /v1/categories | REST only | none |
| Autocomplete | GET /v1/autocomplete | REST only | q |
| Store detail | GET /v1/stores/{storeId} | REST only | storeId |

Search and category: page 1–50, limit 1–24, default zip 55403 and store_id 1375. Search sort: relevance, price_low, price_high, rating_high, bestselling, newest. Stock and store finder: limit 1–20. Reviews and questions: page 1–100, limit 1–50.

Use one credential header: Authorization: Bearer or API-KEY. A REST Idempotency-Key replays an identical successful request without another charge; different inputs return 409. Use fresh keys for new observations and pages. MCP calls are not deduplicated by the REST mechanism.

Rate limits are per workspace: Basic 10 requests per minute and 1 concurrent; paid plans 60 per minute and 5 concurrent. Honor Retry-After on 429; use bounded retries for transient failures. Do not retry bad credentials, invalid inputs, or exhausted quota. GET /usage and GET /requests are free account calls.

Cache windows: stock 15 minutes; search, category and product 1 hour; reviews, questions and autocomplete 6 hours; stores and category tree 24 hours. Unsupported: account login, cart, checkout, orders, price history, non-US markets, webhooks, GraphQL.
