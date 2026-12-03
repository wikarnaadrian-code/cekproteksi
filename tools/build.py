#!/usr/bin/env python3
"""Bangun halaman artikel statis dari artikel/_src/*.md.

Pakai: python3 tools/build.py            (tulis ke repo)
       python3 tools/build.py --check    (cek aturan saja, tanpa menulis)

Format sumber (artikel/_src/<slug>.md):
---
title: Judul artikel
description: Ringkasan 1-2 kalimat untuk Google (maks ~155 karakter)
date: 2026-08-11
updated: 2026-12-03        (opsional)
tag: Asuransi Kesehatan
---
Isi markdown. Tulis [[cta]] di satu baris untuk kotak ajakan tes di tengah artikel.
Kotak ajakan di akhir artikel selalu ada.
"""
import argparse, datetime, html, json, pathlib, re, sys

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://cekproteksi.vercel.app'
AUTHOR = 'Adrian Wikarna'
AUTHOR_ROLE = 'Financial Consultant, Prudential Indonesia'
AUTHOR_CRED = 'AAJI 15233304'
THREADS = 'adrianwikarna'

# Aturan konten (lihat tasks/lessons.md). Build gagal kalau dilanggar.
BANNED = [
    (r'—', 'em dash (—): pakai koma, titik, atau titik dua'),
    (r'(?i)\bpru[a-z]*\b', 'nama produk atau merek perusahaan di isi artikel'),
    (r'(?i)\bsungkan\b', 'kata "sungkan"'),
]
BULAN = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()


def tgl(d):
    return f'{d.day} {BULAN[d.month - 1]} {d.year}'


def parse(p):
    raw = p.read_text(encoding='utf-8')
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
    if not m:
        sys.exit(f'{p.name}: front matter tidak ditemukan')
    meta = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
    for k in ('title', 'description', 'date'):
        if not meta.get(k):
            sys.exit(f'{p.name}: "{k}" wajib diisi')
    meta['slug'] = p.stem
    meta['date'] = datetime.date.fromisoformat(meta['date'])
    meta['updated'] = datetime.date.fromisoformat(meta['updated']) if meta.get('updated') else meta['date']
    meta['body'] = m.group(2)
    return meta


def lint(a):
    errs = []
    text = a['title'] + '\n' + a['description'] + '\n' + a['body']
    for pat, why in BANNED:
        for hit in re.finditer(pat, text):
            line = text[: hit.start()].count('\n') + 1
            errs.append(f"{a['slug']}.md baris ~{line}: {why} -> '{hit.group(0)}'")
    if len(a['description']) > 170:
        errs.append(f"{a['slug']}.md: description {len(a['description'])} karakter, maks 170")
    return errs


CSS = """
:root{--bg:#fbf3e9;--card:#fffdf9;--ink:#14213d;--mut:#6a6470;--a:#a3202b;--soft:#f6dfcb;--line:#ebdac6;--edge:#dec7ac;color-scheme:light dark}
@media (prefers-color-scheme:dark){:root{--bg:#1a1316;--card:#261c20;--ink:#f4ecea;--mut:#b3a5a8;--a:#ff7078;--soft:#3a2428;--line:#3d2c31;--edge:#4b383e}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 Inter,system-ui,sans-serif}
.w{max-width:680px;margin:0 auto;padding:0 18px 48px}
header{display:flex;justify-content:space-between;align-items:center;padding:16px 0;gap:12px}
header a{color:var(--ink);text-decoration:none;font:700 18px Fraunces,Georgia,serif}
header nav a{font:600 14px Inter,sans-serif;color:var(--a)}
h1,h2,h3{font-family:Fraunces,Georgia,serif;line-height:1.2;letter-spacing:-.01em}
h1{font-size:34px;margin:18px 0 10px}h2{font-size:25px;margin:36px 0 10px}h3{font-size:20px;margin:28px 0 8px}
a{color:var(--a)}.eb{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--a);font-weight:600}
.meta{color:var(--mut);font-size:14px}
article p,article li{font-size:17px}
article table{width:100%;border-collapse:collapse;font-size:15px;margin:16px 0;display:block;overflow-x:auto}
article th,article td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
article th{background:var(--soft)}
article img{max-width:100%;height:auto;border-radius:14px;display:block;margin:16px 0}
blockquote{margin:16px 0;padding:10px 16px;border-left:3px solid var(--a);background:var(--card);border-radius:4px 12px 12px 4px}
.cta{background:var(--card);border:1.5px solid var(--edge);box-shadow:0 4px 0 var(--edge);border-radius:20px;padding:18px;margin:28px 0}
.cta b{font:700 20px/1.25 Fraunces,Georgia,serif;display:block;margin-bottom:6px}
.cta p{margin:0 0 12px;color:var(--mut);font-size:15px}
.btn{display:block;text-align:center;background:var(--a);color:#fff;text-decoration:none;font-weight:600;border-radius:14px;padding:14px}
@media (prefers-color-scheme:dark){.btn{color:#2b0b0f}}
.au{display:flex;gap:12px;align-items:center;border-top:1px solid var(--line);padding-top:18px;margin-top:36px;font-size:14px;color:var(--mut)}
.au .ini{flex:none;width:48px;height:48px;border-radius:50%;display:grid;place-items:center;background:var(--soft);color:var(--a);font-weight:700}
.au b{color:var(--ink);display:block}
.li{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px;margin:12px 0;text-decoration:none;color:var(--ink)}
.li b{font:700 19px/1.3 Fraunces,Georgia,serif;display:block;margin:4px 0}.li span{color:var(--mut);font-size:14px}
.foot{font-size:12px;color:var(--mut);opacity:.8;margin-top:40px;line-height:1.55}
"""

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">'
HEADER = '<header><a href="/artikel/">Bedah Asuransi</a><nav><a href="/">Tes Kesiapan Finansial</a></nav></header>'
FOOT = '<p class="foot">Artikel ini bersifat edukasi dan disusun secara mandiri, bukan materi resmi perusahaan asuransi mana pun, dan bukan nasihat keuangan pribadi. Premi, manfaat, dan ketentuan sebenarnya mengikuti dokumen resmi perusahaan asuransi.</p>'


def cta(end=False):
    t = 'Sudah cukup belum perlindungan kamu?' if end else 'Penasaran posisi kamu sendiri?'
    return (f'<div class="cta"><b>{t}</b><p>Isi Tes Kesiapan Finansial: 3 menit, gratis, '
            'hitungannya terjadi di HP kamu sendiri. Hasilnya langsung keluar: dana darurat, '
            'kesehatan, penyakit kritis, jiwa, pensiun, dan pendidikan anak.</p>'
            '<a class="btn" href="/">Cek kesiapan saya</a></div>')


def page(title, desc, canon, body, extra_head=''):
    t = html.escape(title)
    d = html.escape(desc, quote=True)
    return f'''<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="format-detection" content="telephone=no">
<title>{t}</title><meta name="description" content="{d}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="article"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/og.png"><meta property="og:locale" content="id_ID">
<meta name="twitter:card" content="summary_large_image">{extra_head}
{FONTS}<style>{CSS}</style></head>
<body><div class="w">{HEADER}{body}{FOOT}</div></body></html>
'''


def render_article(a):
    md = markdown.Markdown(extensions=['tables', 'sane_lists'])
    parts = a['body'].split('\n[[cta]]\n')
    body = cta().join(md.reset().convert(p) for p in parts)
    if len(parts) == 1:  # tanpa [[cta]]: sisipkan otomatis sebelum subjudul ke-3 kalau artikelnya panjang
        hs = [m.start() for m in re.finditer(r'<h2[ >]', body)]
        if len(hs) >= 5:
            body = body[:hs[2]] + cta() + body[hs[2]:]
    canon = f"{SITE}/artikel/{a['slug']}/"
    ld = {
        '@context': 'https://schema.org', '@type': 'Article', 'headline': a['title'],
        'description': a['description'], 'datePublished': a['date'].isoformat(),
        'dateModified': a['updated'].isoformat(), 'inLanguage': 'id-ID', 'mainEntityOfPage': canon,
        'image': f'{SITE}/og.png',
        'author': {'@type': 'Person', 'name': AUTHOR, 'jobTitle': 'Financial Consultant',
                   'sameAs': [f'https://www.threads.com/@{THREADS}']},
    }
    upd = f" · diperbarui {tgl(a['updated'])}" if a['updated'] != a['date'] else ''
    tag = html.escape(a.get('tag') or 'Bedah Asuransi')
    main = (f'<article><div class="eb">{tag}</div><h1>{html.escape(a["title"])}</h1>'
            f'<p class="meta">{AUTHOR} · {tgl(a["date"])}{upd}</p>{body}{cta(True)}</article>'
            f'<div class="au"><span class="ini">AW</span><span><b>{AUTHOR}</b>{AUTHOR_ROLE} · {AUTHOR_CRED}<br>'
            f'Threads <a href="https://www.threads.com/@{THREADS}" rel="noopener">@{THREADS}</a></span></div>')
    head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    return page(a['title'], a['description'], canon, main, head)


def render_index(arts):
    items = ''.join(
        f'<a class="li" href="/artikel/{a["slug"]}/"><span>{html.escape(a.get("tag") or "Bedah Asuransi")} · {tgl(a["date"])}</span>'
        f'<b>{html.escape(a["title"])}</b><span>{html.escape(a["description"])}</span></a>' for a in arts)
    main = ('<div class="eb">Bedah Asuransi</div><h1>Yuk kita bedah, sebelum tanda tangan.</h1>'
            '<p class="meta">Tulisan soal asuransi dan perencanaan keuangan, dibahas pakai hitungan, bukan janji.</p>'
            + cta() + items)
    return page('Bedah Asuransi: artikel asuransi dan perencanaan keuangan',
                'Kumpulan artikel soal asuransi kesehatan, penyakit kritis, jiwa, dan perencanaan keuangan. Dibahas pakai hitungan, bukan janji.',
                f'{SITE}/artikel/', main)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--src', default=str(ROOT / 'artikel' / '_src'))
    ap.add_argument('--out', default=str(ROOT))
    o = ap.parse_args()
    src, out = pathlib.Path(o.src), pathlib.Path(o.out)
    arts = sorted((parse(p) for p in src.glob('*.md')), key=lambda a: a['date'], reverse=True)
    errs = [e for a in arts for e in lint(a)]
    if errs:
        print('ATURAN DILANGGAR:\n' + '\n'.join(errs))
        sys.exit(1)
    print(f'{len(arts)} artikel lolos cek aturan.')
    if o.check:
        return
    for a in arts:
        d = out / 'artikel' / a['slug']
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(render_article(a), encoding='utf-8')
    (out / 'artikel').mkdir(parents=True, exist_ok=True)
    (out / 'artikel' / 'index.html').write_text(render_index(arts), encoding='utf-8')
    urls = [(f'{SITE}/', datetime.date.today()), (f'{SITE}/artikel/', max([a['updated'] for a in arts], default=datetime.date.today()))]
    urls += [(f"{SITE}/artikel/{a['slug']}/", a['updated']) for a in arts]
    sm = ''.join(f'<url><loc>{u}</loc><lastmod>{d.isoformat()}</lastmod></url>' for u, d in urls)
    (out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + sm + '</urlset>\n', encoding='utf-8')
    (out / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')
    print(f'Selesai: {len(arts)} halaman artikel, artikel/index.html, sitemap.xml, robots.txt')


if __name__ == '__main__':
    main()
