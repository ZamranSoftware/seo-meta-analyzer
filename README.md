# SEO Meta Analyzer

A lightweight Python CLI tool that audits any webpage for common SEO issues — missing titles, meta descriptions, heading structure, image alt texts, Open Graph tags, and more.

## Features

- Title & meta description length checks
- H1–H6 heading structure analysis
- Image alt text audit
- Open Graph tag detection
- Canonical URL validation
- Robots meta tag check
- Internal vs. external link count
- JSON output for pipeline integration

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Basic analysis
python seo_meta_analyzer.py https://example.com

# JSON output
python seo_meta_analyzer.py https://example.com --json
```

## Example Output

```
============================================================
  SEO Analysis: https://example.com
============================================================

  Status Code:    200
  Title:          Example Domain [14 chars]
  Description:    (missing) [0 chars]
  Canonical:      (not set)
  Images:         0 total, 0 missing alt
  Links:          0 internal, 1 external

  Issues (3):
    [X] Missing meta description
    [i] No canonical URL specified
    [i] No Open Graph tags found
```

## License

MIT
