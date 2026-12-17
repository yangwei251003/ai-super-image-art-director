"""Editorial notes are for the bundled fictional brief only, not matcher output."""
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).parent
NOTES = {
    'annotated_product_story': (
        '不交叉引导线', '让读者沿引导线找到部件，适合课堂拆解。',
        '保留引导线，但不要给虚构设备标技术参数。',
        '标线会分散第一眼的注意力，留到讲解页。'),
    'kinetic_clay': (
        '连续体块', '用体量和形变传达动感，适合活动封面。',
        '柔软形变可能暗示真实材质，削弱结构说明。',
        '让体块按大小变化，保留圆和矩形的识别特征。'),
    'data_constellation': (
        '向外扩散', '有真实关系数据时，可以把节点和来源逐个对应。',
        '没有节点来源，连线会让人误以为存在真实关系。',
        '亮点有吸引力，但缺少关系数据。先补来源再考虑。'),
}

# Composition diagrams only. They do not depict measured data or model outputs.
DIAGRAMS = {
    'annotated_product_story': """
        <rect width="300" height="112" fill="#e5e8d9"/>
        <g fill="none" stroke="#c3ccbd"><path d="M0 28H300M0 56H300M0 84H300M75 0V112M150 0V112M225 0V112"/></g>
        <rect x="109" y="20" width="82" height="72" rx="9" fill="#214451"/>
        <circle cx="150" cy="56" r="25" fill="#a1ded3"/><circle cx="150" cy="56" r="14" fill="#285563"/>
        <g stroke="#15323c" stroke-width="2" fill="none"><path d="M25 83H70L116 49M181 70L226 30H276"/></g>
        <g fill="#be501d"><circle cx="116" cy="49" r="4"/><circle cx="181" cy="70" r="4"/></g>
        <path d="M25 91H56M248 22H276" stroke="#546f70" stroke-width="3"/>""",
    'kinetic_clay': """
        <defs><radialGradient id="plastic" cx=".28" cy=".2" r=".77">
        <stop stop-color="#ffebc2"/><stop offset=".58" stop-color="#f79769"/><stop offset="1" stop-color="#a54140"/>
        </radialGradient></defs>
        <rect width="300" height="112" fill="#e1b4a4"/>
        <g fill="#bc8f85"><ellipse cx="208" cy="98" rx="56" ry="5"/><ellipse cx="108" cy="95" rx="39" ry="3"/></g>
        <g fill="url(#plastic)"><circle cx="34" cy="78" r="10"/><circle cx="67" cy="59" r="17"/>
        <rect x="94" y="15" width="54" height="54" rx="16" transform="rotate(19 121 42)"/>
        <circle cx="208" cy="55" r="43"/></g><circle cx="209" cy="55" r="15" fill="#9f4442"/>""",
    'data_constellation': """
        <rect width="300" height="112" fill="#041828"/>
        <g fill="none" stroke="#53949c"><path d="M31 28L98 81L152 52L222 29L272 66M31 28L152 52L191 91M152 52L127 18M222 29L251 12"/></g>
        <g fill="#89efde"><circle cx="31" cy="28" r="4"/><circle cx="98" cy="81" r="6"/>
        <circle cx="222" cy="29" r="6"/><circle cx="272" cy="66" r="3"/><circle cx="191" cy="91" r="3"/>
        <circle cx="127" cy="18" r="3"/><circle cx="251" cy="12" r="2"/></g>
        <circle cx="152" cy="52" r="14" fill="#fed980"/><circle cx="152" cy="52" r="24" fill="none" stroke="#fed980"/>""",
}

def build_board(folder, styles, output):
    brief = json.loads((folder/'brief.json').read_text(encoding='utf-8'))
    if brief != json.loads((HERE/'offline_brief.json').read_text(encoding='utf-8')):
        raise ValueError('This editorial example requires the bundled synthetic brief.')
    packages = json.loads((folder/'prompt-packages.json').read_text(encoding='utf-8'))
    by_id = {p['style_id']: p for p in packages}
    if (len(styles) != 3 or len(packages) != 3 or set(by_id) != set(NOTES)
            or {s['id'] for s in styles} != set(NOTES)):
        raise ValueError('Unexpected directions for the editorial example.')
    cards = []
    for s in styles:
        key = s['id']
        p = by_id[key]
        if p['exact_text'] != brief['exact_text']:
            raise ValueError('Required text differs from the original brief.')
        focus, use, lesson, poster = NOTES[key]
        fields = []
        for label, field in [('构图','composition_prompt'),('光线','lighting_prompt'),('材质','material_prompt')]:
            value = escape(p[field])
            if field == 'composition_prompt':
                if focus not in value:
                    raise ValueError('Recheck the composition excerpt for '+key)
                value = value.replace(focus, f'<mark>{focus}</mark>')
            fields.append(f'<dt>{label}</dt><dd>{value}</dd>')
        negatives = '、'.join(escape(x) for x in p['negative_prompt'][:3])
        cards.append(f"""
        <article data-style="{key}" data-lesson="{escape(lesson)}" data-poster="{escape(poster)}">
          <div class="tag"><span>{escape(s['family'])}</span><b>匹配 {int(s['score'])}</b></div>
          <h3>{escape(s['name_zh'])}</h3>
          <svg aria-hidden="true" viewBox="0 0 300 112">{DIAGRAMS[key]}</svg>
          <span class="decision"></span>
          <p class="why"></p>
          <dl>{''.join(fields)}</dl>
          <details><summary>适用场景与避坑</summary><p>{escape(use)}</p><p>避免使用　{negatives}</p>
          <p>{escape(s['reason'])}</p></details>
          <button class="choose" type="button" aria-pressed="false">选这个方向</button>
        </article>""")
    for name in ('directions.css','directions.js'):
        (output/name).write_bytes((HERE/name).read_bytes())
    return f"""
    <section id="directions" aria-labelledby="board-title">
      <div class="eyebrow">01 / CREATIVE REVIEW</div>
      <h2 id="board-title">同一个需求，三个视觉方向</h2>
      <p>为学生和创作者设计一张虚构设备海报。只用圆与矩形，保留
      <b>{' · '.join(escape(t) for t in brief['exact_text'])}</b> 两句原文。</p>
      <p class="meta">下图是构图示意，不是模型成图。匹配分取自标签权重。切换传播目标可查看编辑建议，分数保持不变。选择个人方案不会修改原始排序。</p>
      <div class="goals" role="group" aria-label="传播目标">
        <button type="button" data-goal="lesson">讲清结构</button>
        <button type="button" data-goal="poster">吸引注意</button>
      </div>
      <div class="shortlist" aria-label="三案速览"></div>
      <div class="compare">{''.join(cards)}</div>
      <div class="plan"><div><strong role="status"></strong><p></p></div>
        <button type="button" id="save-plan">下载取舍单</button>
        <button type="button" id="default-plan">恢复建议</button>
      </div>
      <noscript>当前可阅读实际提示词。启用 JavaScript 后可切换目标、评审和导出。</noscript>
    </section>"""
