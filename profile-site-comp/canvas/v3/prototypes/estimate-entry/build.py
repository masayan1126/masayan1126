"""Compare five private estimate-entry layouts using the approved PR video."""
from pathlib import Path
from html import escape
from copy import deepcopy
from bs4 import BeautifulSoup
import json
import shutil

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
SITE = PROJECT / 'output/editorial-concept/site'
OUT = SITE / '__review/estimate-entry'
PATTERNS = [
    ('a', '見出しの横', 'PCは見出しの右、スマホは見出しの下へ。短いリンクを太めにして、入口を見つけやすくします。'),
    ('b', '動画の前に黒ボタン', '制作例より先に見積もりの入口を置く案。依頼を検討している方に向けて、操作を強く示します。'),
    ('c', '動画の下に白ボタン', '制作例を見たあとに料金を確認する順序。動画の視聴リンクとは間隔を空けます。'),
    ('d', '動画と横並び', 'PCでは動画と見積もりを左右に配置。スマホは縦に並べ、制作例と料金の入口をまとめます。'),
    ('e', 'PR欄だけの固定案内', 'PR欄を見ている間だけ、画面下に見積もりを表示。スクロール中も入口を残します。'),
]


def link(style='text'):
    return f'<a class="estimate-entry-link entry-{style}" href="/pricing/" aria-label="PR動画の料金を見積もる"><span>料金を見積もる</span><span aria-hidden="true">→</span></a>'


def floating(example=False):
    attrs = ' class="estimate-entry-floating entry-floating-example"' if example else ' id="estimate-entry-dock" class="estimate-entry-floating" hidden'
    return f'<aside{attrs} aria-label="PR制作のお見積もり"><p>PR制作のお見積もり</p>{link("primary")}</aside>'


def section(original, key, example=False):
    node = deepcopy(original)
    node['class'] = node.get('class', []) + ['estimate-entry-region', 'entry-layout-' + key]
    if example:
        node.attrs.pop('id', None)
    for old in node.select('.pr-estimate-link'):
        old.decompose()
    group = node.select_one('.activity-group')
    header = node.select_one('.pr-section-header')
    card = node.select_one('.pr-video-card')
    if key == 'a':
        header.append(BeautifulSoup(link(), 'html.parser'))
    elif key == 'b':
        card.insert_before(BeautifulSoup('<div class="estimate-entry-before">' + link('primary') + '</div>', 'html.parser'))
    elif key == 'c':
        group.append(BeautifulSoup('<div class="estimate-entry-after">' + link('secondary') + '</div>', 'html.parser'))
    elif key == 'd':
        card.extract()
        group.append(BeautifulSoup('<div class="estimate-entry-split">' + str(card) + '<div class="estimate-entry-invitation"><p>本編・ショート・Xの概算料金</p>' + link('primary') + '</div></div>', 'html.parser'))
    elif example:
        group.append(BeautifulSoup('<p class="floating-example-label">PR欄の閲覧中に表示</p>' + floating(True), 'html.parser'))
    return node


def build():
    source = (SITE / 'index.html').read_text()
    current = BeautifulSoup(source, 'html.parser')
    original = current.select_one('#product-pr')
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ('entry.css', 'review.css', 'review.mjs'):
        shutil.copyfile(HERE / name, OUT / name)
    choices, jumps, options = [], [], []
    for key, label, note in PATTERNS:
        proposal = BeautifulSoup(source, 'html.parser')
        proposal.select_one('#product-pr').replace_with(section(original, key))
        proposal.title.string = key.upper() + '案・' + label + ' | 見積もりへの入口'
        proposal.head.append(proposal.new_tag('link', attrs={'rel':'stylesheet', 'href':'/__review/estimate-entry/entry.css'}))
        if key == 'e':
            proposal.body.append(BeautifulSoup(floating(), 'html.parser'))
            proposal.head.append(proposal.new_tag('script', attrs={'type':'module','src':'/__review/estimate-entry/review.mjs'}))
        (OUT / (key + '.html')).write_text(str(proposal))
        recommended = '<span class="recommended">おすすめ</span>' if key == 'a' else ''
        choices.append(f'<li class="candidate" id="proposal-{key}"><h2>{key.upper()}　{label}{recommended}</h2><p class="candidate-note">{note}</p><div class="stage">{section(original, key, True)}</div><button class="preview-button" type="button" data-preview="{key}" aria-label="{key.upper()}案をトップページで確認">トップで見る <span aria-hidden="true">→</span></button></li>')
        jumps.append(f'<a href="#proposal-{key}">{key.upper()} {label}</a>')
        options.append(f'<option value="{key}">{key.upper()}｜{label}</option>')
    html = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>見積もりへの入口・5案 | Miyabiya Studio</title><link rel="stylesheet" href="review.css"><link rel="stylesheet" href="entry.css"><script type="module" src="review.mjs"></script></head><body>
<main class="review-shell" id="review-top"><header class="review-intro"><h1>見積もりへの入口・5案</h1><p>動画カードはそのままに、見積もりリンクの位置と見せ方を比較できます。</p></header>
<div class="view-tabs" role="tablist" aria-label="比較の表示"><button role="tab" id="compare-tab" aria-controls="compare-view" aria-selected="true" type="button">5案を比較</button><button role="tab" id="context-tab" aria-controls="context-view" aria-selected="false" tabindex="-1" type="button">トップで確認</button></div>
<section id="compare-view" role="tabpanel" aria-labelledby="compare-tab"><nav class="jump-links" aria-label="案に移動">{''.join(jumps)}</nav><ol class="choices">{''.join(choices)}</ol><a class="back-top" href="#review-top">5案の先頭へ戻る ↑</a></section>
<section id="context-view" role="tabpanel" aria-labelledby="context-tab" hidden><div class="context-tools"><label for="context-choice">表示する案</label><select id="context-choice">{''.join(options)}</select></div><p class="context-note">E案は、PR欄が画面内にある間だけ下の案内を表示します。</p><iframe id="context-frame" title="トップページで確認"></iframe></section></main></body></html>'''
    (OUT / 'index.html').write_text(html)
    (OUT / 'manifest.json').write_text(json.dumps({'patterns':[{'id':k,'name':l,'note':n} for k,l,n in PATTERNS], 'recommendation':'a','destination':'/pricing/','homepage_modified':False,'public_modified':False},ensure_ascii=False,indent=2)+'\n')
    print(OUT / 'index.html')


if __name__ == '__main__':
    build()
