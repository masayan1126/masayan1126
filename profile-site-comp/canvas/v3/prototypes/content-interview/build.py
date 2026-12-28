"""Build the interview inside the existing private site review."""
from pathlib import Path
import copy
import html
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
OUT = PROJECT / 'output/editorial-concept/site/__review/content'
SKILL = Path.home() / '.codex/skills/create-content-outline-with-interview/scripts'
sys.path.insert(0, str(HERE.parent / 'editorial'))
from monochrome import neutralize_css
from bs4 import BeautifulSoup


def build():
    spec = importlib.util.spec_from_file_location('interview_review', SKILL / 'render_review.py')
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    plan = json.loads((HERE / 'content-plan.json').read_text())
    # The owner asked to split Web development and AI adoption while keeping
    # the other candidates. Validate all six locally; keep the skill unchanged.
    base_validate = renderer.validate
    def validate_local(value):
        question = value.get('current_question') or {}
        if not question.get('allow_six_options'):
            return base_validate(value)
        options = question.get('options', [])
        if len(options) != 6 or [item['id'] for item in options] != list('ABCDEF'):
            raise ValueError('The six-option question needs distinct A to F choices')
        for indexes in ([0,1,2,3,4], [0,1,2,3,5]):
            subset = copy.deepcopy(value)
            selected = [copy.deepcopy(options[index]) for index in indexes]
            selected[-1]['id'] = 'E'
            subset['current_question']['options'] = selected
            base_validate(subset)
    renderer.validate = validate_local
    soup = BeautifulSoup(renderer.render(plan, prefix='site-content-interview'), 'html.parser')
    if plan.get('implementation'):
        current = soup.select_one('#site-content-interview-question')
        current.clear()
        current.append(BeautifulSoup('<h3>4つの活動を中心に組み直しました</h3><p>AI活用支援・製品PR・登壇・技術発信／個人開発を、トップとメニューの中心にしました。</p><p><a href="/">ローカルサイトを見る ↗</a></p><p>ページごとの配置と、詳しい情報を移した先は「構成案」で確認できます。</p>', 'html.parser'))
        soup.select_one('.ci-status').string = '方針をローカルサイトに反映・画面の確認待ち'
    for style in soup.select('style'):
        style.string = neutralize_css(style.get_text())
    # Keep the review consistent with the adopted monochrome, three-size site.
    custom = soup.new_tag('style')
    custom.string = (HERE / 'review.css').read_text()
    soup.body.append(custom)
    catalog = soup.new_tag('details', id='site-content-inventory')
    catalog.append(BeautifulSoup(
        '<summary>現在の掲載内容を確認する（' + str(len(plan['inventory'])) + '項目）</summary>'
        '<p>優先する4活動を基準に配置しました。編集上の判断は、本人の回答と分けて記録しています。</p>'
        '<div class="ci-grid">' + ''.join(
            '<article><h4>' + html.escape(item['label']) + '</h4><p>現在：'
            + html.escape('、'.join(item.get('proposed_locations', item['current_locations']))) + '</p><p>'
            + html.escape(item.get('decision_status', '未判断')) + '</p></article>'
            for item in plan['inventory']
        ) + '</div>', 'html.parser'))
    soup.select_one('#site-content-interview-outline').append(catalog)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'index.html').write_text(str(soup))
    # This is an interview brief, not an adopted page structure.
    question = plan.get('current_question')
    current = question['prompt'] if question else '構成案の確認'
    priorities = plan.get('prioritized_outcomes', [])
    priority_text = ''
    if priorities:
        priority_text = '## 優先する成果\n\n' + '\n'.join(
            '- ' + item['label'] for item in priorities
        ) + '\n\n4つは同じ粒度で紹介します。並び順は今回の編集案です。\n\n'
    (HERE / 'outline.md').write_text(
        '# サイトの掲載内容（構成案）\n\n'
        '正本は content-plan.json です。本人の指示により、4活動を中心としたローカルサイトへ反映しました。\n\n'
        + priority_text +
        '## 今回決めること\n\n' + current + '\n\n'
        '具体的な掲載先と配置は、content-plan.json の outline と inventory に記録しています。\n'
        '公開サイトへの反映は行っていません。\n')
    print(OUT / 'index.html')


if __name__ == '__main__':
    build()
