"""Standard-library InStockFetch client. No automatic retries or redirects."""
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE_URL = "https://instockfetch.com"
ALLOWED = re.compile(r"/(?:v1/(?:search|category|categories|autocomplete|stores|capabilities)|v1/(?:product|availability|reviews|questions)/[0-9]{1,12}|v1/stores/[0-9]{1,5}|usage|requests)")
SORTS = ["relevance", "price_low", "price_high", "rating_high", "bestselling", "newest"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get(path, params=None, *, key=None, idempotency_key=None):
    if not ALLOWED.fullmatch(path):
        raise ValueError("Unsupported InStockFetch path")
    key = (key or os.environ.get("INSTOCKFETCH_API_KEY", "")).strip()
    if not key:
        raise ValueError("Set INSTOCKFETCH_API_KEY")
    params = {k: v for k, v in (params or {}).items() if v is not None}
    url = BASE_URL + path + ("?" + urllib.parse.urlencode(params) if params else "")
    request = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + key, "Accept": "application/json",
        "Idempotency-Key": idempotency_key or str(uuid.uuid4()),
    })
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=65) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"InStockFetch HTTP {error.code}; request ID: {error.headers.get('x-request-id', 'unavailable')}") from None
    except urllib.error.URLError:
        raise RuntimeError("Could not reach InStockFetch; retry deliberately with the same idempotency key") from None


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Call one InStockFetch operation; successful data calls cost one request.")
    parser.add_argument("operation", choices=["search", "category", "product", "stock", "reviews", "stores", "usage"])
    parser.add_argument("--q")
    parser.add_argument("--category-id")
    parser.add_argument("--tcin")
    parser.add_argument("--zip")
    parser.add_argument("--store-id")
    parser.add_argument("--sort", choices=SORTS)
    parser.add_argument("--page", type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--idempotency-key")
    args = parser.parse_args()
    op = args.operation
    if args.zip is not None and not re.fullmatch(r"[0-9]{5}", args.zip):
        parser.error("--zip must be five digits")
    if args.store_id is not None and not re.fullmatch(r"[0-9]{1,5}", args.store_id):
        parser.error("--store-id must be 1–5 digits")
    if op in ("product", "stock", "reviews") and not re.fullmatch(r"[0-9]{1,12}", args.tcin or ""):
        parser.error(f"{op} requires --tcin with 1–12 digits")
    if op in ("stock", "stores") and not args.zip:
        parser.error(f"{op} requires --zip")
    max_limit = {"search": 24, "category": 24, "stock": 20, "stores": 20, "reviews": 50}.get(op)
    max_page = {"search": 50, "category": 50, "reviews": 100}.get(op)
    if args.limit is not None and (max_limit is None or not 1 <= args.limit <= max_limit):
        parser.error(f"--limit must be 1–{max_limit} for {op}" if max_limit else f"{op} does not accept --limit")
    if args.page is not None and (max_page is None or not 1 <= args.page <= max_page):
        parser.error(f"--page must be 1–{max_page} for {op}" if max_page else f"{op} does not accept --page")
    params = {"zip": args.zip, "limit": args.limit, "page": args.page}
    if op == "search":
        if not args.q or not 1 <= len(args.q.strip()) <= 200:
            parser.error("search requires --q with 1–200 characters")
        path = "/v1/search"
        params.update(q=args.q.strip(), store_id=args.store_id, sort=args.sort)
    elif op == "category":
        if not re.fullmatch(r"[a-zA-Z0-9]{2,12}", args.category_id or ""):
            parser.error("category requires --category-id with 2–12 letters or digits")
        path = "/v1/category"
        params.update(category_id=args.category_id, store_id=args.store_id)
    elif op == "product":
        path = "/v1/product/" + args.tcin
        params.update(store_id=args.store_id)
    elif op == "stock":
        path = "/v1/availability/" + args.tcin
    elif op == "reviews":
        path = "/v1/reviews/" + args.tcin
        params["zip"] = None
    elif op == "stores":
        path = "/v1/stores"
    else:
        path, params = "/usage", {}
    print(json.dumps(get(path, params, idempotency_key=args.idempotency_key), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError) as error:
        raise SystemExit(str(error)) from None
