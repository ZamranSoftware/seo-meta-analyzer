#!/usr/bin/env python3
"""Analyze any webpage for common SEO issues."""

import sys
import json
import argparse
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def analyze(url: str) -> dict:
    headers = {"User-Agent": "SEO-Meta-Analyzer/1.0"}
    resp = requests.get(url, headers=headers, timeout=15)
    soup = BeautifulSoup(resp.text, "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else None

    meta_desc = soup.find("meta", attrs={"name": "description"})
    description = meta_desc["content"] if meta_desc and meta_desc.get("content") else None

    meta_robots = soup.find("meta", attrs={"name": "robots"})
    robots = meta_robots["content"] if meta_robots and meta_robots.get("content") else None

    canonical = soup.find("link", attrs={"rel": "canonical"})
    canonical_url = canonical["href"] if canonical and canonical.get("href") else None

    og_tags = {}
    for tag in soup.find_all("meta", attrs={"property": lambda v: v and v.startswith("og:")}):
        og_tags[tag["property"]] = tag.get("content", "")

    headings = {}
    for level in range(1, 7):
        found = soup.find_all(f"h{level}")
        if found:
            headings[f"h{level}"] = [h.get_text(strip=True) for h in found]

    images = soup.find_all("img")
    images_without_alt = [
        img.get("src", "")[:80]
        for img in images
        if not img.get("alt")
    ]

    links = soup.find_all("a", href=True)
    parsed = urlparse(url)
    internal = [a["href"] for a in links if urlparse(a["href"]).netloc in ("", parsed.netloc)]
    external = [a["href"] for a in links if urlparse(a["href"]).netloc not in ("", parsed.netloc)]

    issues = []

    if not title:
        issues.append({"severity": "critical", "message": "Missing <title> tag"})
    elif len(title) > 60:
        issues.append({"severity": "warning", "message": f"Title too long ({len(title)} chars, max 60)"})
    elif len(title) < 30:
        issues.append({"severity": "warning", "message": f"Title too short ({len(title)} chars, min 30)"})

    if not description:
        issues.append({"severity": "critical", "message": "Missing meta description"})
    elif len(description) > 160:
        issues.append({"severity": "warning", "message": f"Meta description too long ({len(description)} chars, max 160)"})

    if not headings.get("h1"):
        issues.append({"severity": "critical", "message": "Missing H1 tag"})
    elif len(headings["h1"]) > 1:
        issues.append({"severity": "warning", "message": f"Multiple H1 tags found ({len(headings['h1'])})"})

    if images_without_alt:
        issues.append({"severity": "warning", "message": f"{len(images_without_alt)} image(s) missing alt text"})

    if not canonical_url:
        issues.append({"severity": "info", "message": "No canonical URL specified"})

    if not og_tags:
        issues.append({"severity": "info", "message": "No Open Graph tags found"})

    if robots and "noindex" in robots:
        issues.append({"severity": "critical", "message": "Page is set to noindex"})

    return {
        "url": url,
        "status_code": resp.status_code,
        "title": title,
        "title_length": len(title) if title else 0,
        "description": description,
        "description_length": len(description) if description else 0,
        "robots": robots,
        "canonical": canonical_url,
        "og_tags": og_tags,
        "headings": headings,
        "total_images": len(images),
        "images_without_alt": len(images_without_alt),
        "internal_links": len(internal),
        "external_links": len(external),
        "issues": issues,
    }


def print_report(result: dict) -> None:
    print(f"\n{'='*60}")
    print(f"  SEO Analysis: {result['url']}")
    print(f"{'='*60}\n")

    print(f"  Status Code:    {result['status_code']}")
    print(f"  Title:          {result['title'] or '(missing)'} [{result['title_length']} chars]")
    print(f"  Description:    {(result['description'] or '(missing)')[:80]}... [{result['description_length']} chars]")
    print(f"  Canonical:      {result['canonical'] or '(not set)'}")
    print(f"  Robots:         {result['robots'] or '(not set)'}")
    print(f"  Images:         {result['total_images']} total, {result['images_without_alt']} missing alt")
    print(f"  Links:          {result['internal_links']} internal, {result['external_links']} external")

    if result["headings"]:
        print(f"\n  Headings:")
        for level, texts in result["headings"].items():
            for text in texts[:3]:
                print(f"    {level}: {text[:60]}")

    if result["issues"]:
        print(f"\n  Issues ({len(result['issues'])}):")
        icons = {"critical": "X", "warning": "!", "info": "i"}
        for issue in result["issues"]:
            icon = icons.get(issue["severity"], "?")
            print(f"    [{icon}] {issue['message']}")

    print()


def main():
    parser = argparse.ArgumentParser(description="Analyze a webpage for SEO issues")
    parser.add_argument("url", help="URL to analyze")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    url = args.url
    if not url.startswith("http"):
        url = f"https://{url}"

    result = analyze(url)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_report(result)


if __name__ == "__main__":
    main()
