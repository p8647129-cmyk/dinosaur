#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WIKIDINO Full-Auto Builder
- Crawl dinosaur-related categories
- Fetch pages and build static HTML with CC BY-SA attribution
- Generate search index and attribution list
"""
import os, re, json, time, html, pathlib, datetime, argparse
from urllib.parse import quote
import requests

BASE = pathlib.Path(__file__).resolve().parent
PAGES = BASE / "pages"
TEMPL = (BASE / "templates" / "page.html").read_text(encoding="utf-8")
ATTRIB_JSON = BASE / "attributions" / "attribution.json"
CONFIG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))

LANG = CONFIG.get("language","ja")
SEEDS = CONFIG.get("seed_categories",[])
MAX_DEPTH = int(CONFIG.get("max_depth",1))
MAX_PAGES = int(CONFIG.get("max_pages",500))
BLACK = set(CONFIG.get("blacklist_prefixes",[]))
DOWNLOAD_IMAGES = bool(CONFIG.get("download_images", False))

S = requests.Session()
API = f"https://{LANG}.wikipedia.org/w/api.php"

def api(params):
    r = S.get(API, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def fetch_category_members(cat, cont=None):
    """Return (members, next_cont) for a Category: name"""
    params = {
        "action":"query", "list":"categorymembers", "cmtitle":cat,
        "cmlimit": "500", "format":"json"
    }
    if cont:
        params.update(cont)
    data = api(params)
    members = data.get("query",{}).get("categorymembers",[])
    next_cont = data.get("continue")
    return members, next_cont

def crawl_categories(seeds, max_depth=1, limit=1000):
    titles = []
    seen = set()
    queue = [(s,0) for s in seeds]
    while queue and len(titles) < limit:
        cat, depth = queue.pop(0)
        cont=None
        while True:
            mem, cont = fetch_category_members(cat, cont)
            for m in mem:
                title = m.get("title","")
                if any(title.startswith(pfx) for pfx in BLACK):
                    continue
                if title.startswith("Category:"):
                    if depth < max_depth and title not in seen:
                        seen.add(title)
                        queue.append((title, depth+1))
                else:
                    if title not in seen:
                        seen.add(title)
                        titles.append(title)
                        if len(titles) >= limit:
                            break
            if not cont or len(titles) >= limit:
                break
    return titles

def rest_summary(title):
    url = f"https://{LANG}.wikipedia.org/api/rest_v1/page/summary/{quote(title)}"
    r = S.get(url, timeout=20)
    r.raise_for_status()
    return r.json()

def rest_mobile_html(title):
    url = f"https://{LANG}.wikipedia.org/api/rest_v1/page/mobile-html/{quote(title)}"
    r = S.get(url, timeout=30, headers={"Accept":"text/html"})
    r.raise_for_status()
    return r.text

def slugify(title:str)->str:
    s = re.sub(r'[\s/]+','-', title.strip())
    s = re.sub(r'[^0-9A-Za-z\u3040-\u30ff\u3400-\u9fff\-\._]+','', s)
    return s or "page"

def build():
    PAGES.mkdir(exist_ok=True, parents=True)
    titles = crawl_categories(SEEDS, MAX_DEPTH, MAX_PAGES)
    pages_meta = []
    for i, title in enumerate(titles, 1):
        try:
            summary = rest_summary(title)
            full_title = summary.get("title", title)
            desc = summary.get("description","")
            source_url = summary.get("content_urls",{}).get("desktop",{}).get("page") or f"https://{LANG}.wikipedia.org/wiki/{quote(full_title)}"
            history_url = f"{source_url}?action=history"
            retrieved = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
            content_html = rest_mobile_html(full_title)
            content_html = re.sub(r'src="//', 'src="https://', content_html)

            slug = slugify(full_title)
            page_path = PAGES / f"{slug}.html"
            html_out = TEMPL\
                .replace("{{TITLE}}", html.escape(full_title))\
                .replace("{{CONTENT_HTML}}", content_html)\
                .replace("{{SOURCE_URL}}", source_url)\
                .replace("{{HISTORY_URL}}", history_url)\
                .replace("{{RETRIEVED_AT}}", retrieved)\
                .replace("{{MODIFIED}}", "なし")
            page_path.write_text(html_out, encoding="utf-8")
            rel_path = f"pages/{slug}.html"

            pages_meta.append({
                "title": full_title,
                "path": rel_path,
                "source_url": source_url,
                "history_url": history_url,
                "retrieved_at": retrieved,
                "modified": False,
                "description": desc,
                "keywords": [full_title, desc]
            })
            print(f"[{i}/{len(titles)}] Built: {full_title}")
            time.sleep(0.4)
        except Exception as e:
            print("ERROR:", title, e)

    ATTRIB_JSON.write_text(json.dumps({"pages": pages_meta}, ensure_ascii=False, indent=2), encoding="utf-8")
    (BASE/"search_index.json").write_text(json.dumps(pages_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    (BASE/"pages.json").write_text(json.dumps(pages_meta, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    build()
