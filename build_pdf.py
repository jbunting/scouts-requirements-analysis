"""
build_pdf.py — Troop 930 Advancement Focus Analysis
Reads group_data.json and scout_data.json (from build_data.py) and produces the PDF report.

Run: python3 build_pdf.py
     python3 build_pdf.py <group_data.json> <scout_data.json> <output.pdf>
"""

import json
import math
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, PageBreak, HRFlowable, KeepTogether)
from reportlab.lib.colors import HexColor

# ── Defaults ───────────────────────────────────────────────────────────────────
GROUP_DATA_IN = '/home/claude/group_data.json'
SCOUT_DATA_IN = '/home/claude/scout_data.json'
PDF_OUT       = '/mnt/user-data/outputs/troop930_advancement_analysis.pdf'

# ── Palette ────────────────────────────────────────────────────────────────────
DARK    = HexColor('#1A1F2E')
MED     = HexColor('#3D4A6B')
MUTED   = HexColor('#6B7A9F')
BORDER  = HexColor('#D0D6E8')
WHITE   = colors.white
BG_ALT  = HexColor('#F4F5FA')
BG_CARD = HexColor('#F8F9FA')
GOLD    = HexColor('#C8880D')
GREEN   = HexColor('#2E7D32')

P_AXOLOTL  = HexColor('#AA3377')
P_CATFISH  = HexColor('#D55E00')
P_SHARK    = HexColor('#0072B2')

RANK_C = {
    'Scout':        HexColor('#E69F00'),
    'Tenderfoot':   HexColor('#56B4E9'),
    'Second Class': HexColor('#009E73'),
    'First Class':  HexColor('#5C2D91'),
    '—':            MUTED,
}
PATROL_C = {'Axolotl': P_AXOLOTL, 'Catfish': P_CATFISH, 'Shark': P_SHARK}

RANK_INIT  = {'Scout': 'S', 'Tenderfoot': 'T', 'Second Class': '2C', 'First Class': '1C'}
RANK_LEVEL = {'—': 0, 'Scout': 1, 'Tenderfoot': 2, 'Second Class': 3, 'First Class': 4}

def completion_weight(req_rank, scout_rank):
    """1/sqrt(distance) discount: closer requirements are worth more."""
    distance = max(1, RANK_LEVEL.get(req_rank, 1) - RANK_LEVEL.get(scout_rank, 0))
    return 1 / math.sqrt(distance)

def chex(c):
    return '#{:02X}{:02X}{:02X}'.format(int(c.red*255), int(c.green*255), int(c.blue*255))

# ── Style factory ──────────────────────────────────────────────────────────────
_style_cache = {}
def S(name, **kw):
    key = (name, tuple(sorted(kw.items())))
    if key not in _style_cache:
        _style_cache[key] = ParagraphStyle(name, **kw)
    return _style_cache[key]

def rank_tag(rank):
    c = RANK_C.get(rank, MUTED)
    return f'<font name="Helvetica-Bold" size="7" color="{chex(c)}">{rank}</font>'

def scout_chips(scout_list):
    parts = []
    for s in scout_list:
        pc = chex(PATROL_C.get(s['patrol'], MUTED))
        parts.append(
            f'<font name="Helvetica-Bold" size="7.5" color="{pc}">{s["name"]}</font>'
            f'<font size="6.5" color="#8899BB"> ({s["patrol"][0]})</font>')
    return ',  '.join(parts)

# ── Page decorator ─────────────────────────────────────────────────────────────
class PageDeco:
    def __init__(self):
        self.n = 0

    def __call__(self, canv, doc):
        self.n += 1
        w, h = letter
        canv.setFillColor(DARK)
        canv.rect(0, h - 28, w, 28, fill=1, stroke=0)
        canv.setFillColor(WHITE)
        canv.setFont('Helvetica-Bold', 7)
        canv.drawString(36, h - 17, 'TROOP 930')
        canv.setFillColor(HexColor('#8899CC'))
        canv.setFont('Helvetica', 7)
        canv.drawString(98, h - 17, 'Advancement Focus Analysis · 2026')
        canv.drawRightString(w - 36, h - 17, f'p. {self.n}')
        canv.setStrokeColor(BORDER)
        canv.setLineWidth(0.5)
        canv.line(36, 28, w - 36, 28)
        canv.setFillColor(MUTED)
        canv.setFont('Helvetica', 6.5)
        canv.drawCentredString(w / 2, 16, 'Patrol Leaders & Senior Patrol Leader Reference')

# ── Helpers ────────────────────────────────────────────────────────────────────
def sp(h=6):
    return Spacer(1, h)

def hr(thickness=0.5, color=BORDER, spaceBefore=6, spaceAfter=4):
    return HRFlowable(width='100%', thickness=thickness, color=color,
                      spaceAfter=spaceAfter, spaceBefore=spaceBefore)

def calc_scores(group_data):
    scores = []
    for gname, reqs in group_data.items():
        active = [r for r in reqs if r['needs']]
        tc = sum(completion_weight(r['rank'], s['rank']) for r in active for s in r['needs'])
        scouts_reached = len(set(s['name'] for r in active for s in r['needs']))
        bftb = round(tc / len(active), 2) if active else 0
        scores.append({
            'group': gname, 'scouts': scouts_reached,
            'active_reqs': len(active), 'total_reqs': len(reqs),
            'completions': tc, 'bftb': bftb,
        })
    scores.sort(key=lambda x: -x['bftb'])
    return scores

def calc_scores_for_patrol(group_data, patrol):
    scores = []
    for gname, reqs in group_data.items():
        active = [r for r in reqs if any(s['patrol'] == patrol for s in r['needs'])]
        tc = sum(completion_weight(r['rank'], s['rank'])
                 for r in active for s in r['needs'] if s['patrol'] == patrol)
        scouts_reached = len(set(s['name'] for r in active for s in r['needs'] if s['patrol'] == patrol))
        bftb = round(tc / len(active), 2) if active else 0
        if tc > 0:
            scores.append({
                'group': gname, 'scouts': scouts_reached,
                'active_reqs': len(active), 'completions': tc, 'bftb': bftb,
            })
    scores.sort(key=lambda x: -x['bftb'])
    return scores

# ── Build story ────────────────────────────────────────────────────────────────
def build_story(group_data, scout_data):
    scores = calc_scores(group_data)
    TOPIC_ORDER = [s['group'] for s in scores]
    total_completions_all = sum(s['completions'] for s in scores)
    story = []

    # ── COVER ─────────────────────────────────────────────────────────────────
    story += [
        sp(inch),
        Paragraph('TROOP 930', S('ct', fontName='Helvetica-Bold', fontSize=10,
            textColor=GOLD, letterSpacing=3, leading=14)),
        sp(8),
        Paragraph('Advancement<br/>Focus Analysis',
            S('ch', fontName='Helvetica-Bold', fontSize=34, textColor=DARK, leading=40)),
        sp(14),
        HRFlowable(width=1.8*inch, thickness=2, color=GOLD, spaceAfter=14),
        Paragraph('Bang-for-the-buck priority ranking of advancement subject areas<br/>'
                  'Scout rank through First Class · February 2026',
            S('cs', fontName='Helvetica', fontSize=11, textColor=MUTED, leading=16)),
        sp(36),
    ]

    n_scouts = len(scout_data)
    stats = Table(
        [[str(n_scouts), '3', '10'], ['Scouts', 'Patrols', 'Topics']],
        colWidths=[1.4*inch, 1.4*inch, 1.4*inch])
    stats.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'), ('FONTSIZE', (0,0), (-1,0), 22),
        ('TEXTCOLOR', (0,0), (-1,0), DARK),
        ('FONTNAME', (0,1), (-1,1), 'Helvetica'), ('FONTSIZE', (0,1), (-1,1), 8),
        ('TEXTCOLOR', (0,1), (-1,1), MUTED),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,0), 4), ('TOPPADDING', (0,1), (-1,1), 2),
    ]))
    story += [
        stats, sp(10),
        Paragraph('Scout spirit, participation, invite-a-friend, and parent/guardian requirements '
                  'excluded from topic scoring.',
            S('cap', fontName='Helvetica', fontSize=7.5, textColor=MED, leading=11)),
        sp(28), hr(0.5, BORDER, 2, 12),
        Paragraph(
            f'  <font name="Helvetica-Bold" size="8" color="{chex(P_AXOLOTL)}">■ Axolotl</font>    '
            f'<font name="Helvetica-Bold" size="8" color="{chex(P_CATFISH)}">■ Catfish</font>    '
            f'<font name="Helvetica-Bold" size="8" color="{chex(P_SHARK)}">■ Shark</font>',
            S('lg', fontName='Helvetica', alignment=TA_CENTER, leading=12)),
        sp(6),
        Paragraph(
            f'<font name="Helvetica-Bold" size="7.5" color="{chex(RANK_C["Scout"])}">● Scout</font>    '
            f'<font name="Helvetica-Bold" size="7.5" color="{chex(RANK_C["Tenderfoot"])}">● Tenderfoot</font>    '
            f'<font name="Helvetica-Bold" size="7.5" color="{chex(RANK_C["Second Class"])}">● Second Class</font>    '
            f'<font name="Helvetica-Bold" size="7.5" color="{chex(RANK_C["First Class"])}">● First Class</font>',
            S('rl', fontName='Helvetica', alignment=TA_CENTER, leading=12)),
        PageBreak(),
    ]

    # ── SECTION 1: Priority Ranking ───────────────────────────────────────────
    story += [
        Paragraph('Section 1: Topic Priority Ranking',
            S('sec', fontName='Helvetica-Bold', fontSize=15, textColor=DARK, leading=19, spaceAfter=3)),
        Paragraph('BftB = weighted completions ÷ requirements to teach. '
                  'Each completion is discounted by 1/√(rank distance) — '
                  'a next-rank requirement counts fully; a distant one counts less.',
            S('sub', fontName='Helvetica', fontSize=9, textColor=MUTED, leading=13, spaceAfter=10)),
    ]

    hdr = ['#', 'Subject Area', 'Scouts\nReached', 'Teachable\nReqs', 'Wtd.\nCompletions', '% of All\nWork', 'BftB\nScore']
    tdata = [hdr]
    for i, s in enumerate(scores):
        pct = round(s['completions'] / total_completions_all * 100, 1) if total_completions_all else 0
        tdata.append([str(i+1), s['group'], str(s['scouts']),
                      str(s['active_reqs']), f'{s["completions"]:.1f}', f'{pct}%', str(s['bftb'])])

    t = Table(tdata, colWidths=[0.28*inch, 2.2*inch, 0.7*inch, 0.75*inch, 0.82*inch, 0.65*inch, 0.7*inch])
    ts = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), DARK), ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'), ('FONTSIZE', (0,0), (-1,0), 7.5),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, BG_ALT]),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'), ('FONTSIZE', (0,1), (-1,-1), 9),
        ('ALIGN', (0,1), (0,-1), 'CENTER'), ('ALIGN', (2,1), (-1,-1), 'CENTER'),
        ('TEXTCOLOR', (6,1), (6,-1), GOLD), ('FONTNAME', (6,1), (6,-1), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.4, BORDER),
        ('TOPPADDING', (0,0), (-1,-1), 5), ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ])
    for r in range(1, 4):
        ts.add('BACKGROUND', (1,r), (1,r), HexColor('#FFF8E7'))
        ts.add('FONTNAME', (1,r), (1,r), 'Helvetica-Bold')
    t.setStyle(ts)
    story += [t, PageBreak()]

    # ── SECTION 2: Topic Details ──────────────────────────────────────────────
    story += [
        Paragraph('Section 2: Topic Details',
            S('sec2', fontName='Helvetica-Bold', fontSize=15, textColor=DARK, leading=19, spaceAfter=3)),
        Paragraph("Only requirements at least one scout still needs. "
                  "'% of topic' = this requirement's share of total completions within the topic. "
                  "Scouts listed most-to-least affected below each header.",
            S('sub2', fontName='Helvetica', fontSize=9, textColor=MUTED, leading=13, spaceAfter=10)),
    ]

    for score in scores:
        gname = score['group']
        reqs = group_data[gname]
        active_reqs = [r for r in reqs if r['needs']]
        topic_total = sum(len(r['needs']) for r in active_reqs)

        # Most-affected scouts for this topic
        scout_req_count = {}
        for req in active_reqs:
            for s in req['needs']:
                scout_req_count[s['name']] = scout_req_count.get(s['name'], 0) + 1
        sorted_scouts = sorted(scout_req_count.items(), key=lambda x: -x[1])
        affected_parts = []
        for sname, cnt in sorted_scouts:
            sd_entry = scout_data.get(sname, {})
            pc = chex(PATROL_C.get(sd_entry.get('patrol', ''), MUTED))
            affected_parts.append(
                f'<font name="Helvetica-Bold" size="7.5" color="{pc}">{sname}</font>'
                f'<font size="6.5" color="#8899BB"> {cnt}</font>')
        affected_str = ',  '.join(affected_parts)

        hdr_tbl = Table([[
            Paragraph(f'<b>{gname}</b>',
                S(f'th_{gname[:6]}', fontName='Helvetica-Bold', fontSize=11, textColor=DARK, leading=14)),
            Paragraph(
                f'{score["scouts"]} scouts · {score["active_reqs"]} requirements · '
                f'{score["completions"]} completions · <b>BftB: {score["bftb"]}</b>',
                S(f'ts_{gname[:6]}', fontName='Helvetica', fontSize=8, textColor=MUTED,
                  leading=11, alignment=TA_RIGHT)),
        ]], colWidths=[2.8*inch, 3.3*inch])
        hdr_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), BG_CARD), ('LINEABOVE', (0,0), (-1,0), 2, GOLD),
            ('LEFTPADDING', (0,0), (-1,-1), 10), ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 8), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))

        affected_tbl = Table([[
            Paragraph(
                '<font name="Helvetica-Bold" size="7" color="#6B7A9F">MOST AFFECTED → </font>' + affected_str,
                S(f'af_{gname[:6]}', fontName='Helvetica', fontSize=7.5, leading=11)),
        ]], colWidths=[6.1*inch])
        affected_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), HexColor('#EEEFF5')),
            ('LEFTPADDING', (0,0), (-1,-1), 10), ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 4), ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(KeepTogether([hdr_tbl, affected_tbl, sp(3)]))

        for req in active_reqs:
            needs = req['needs']
            pct = round(len(needs) / topic_total * 100, 1) if topic_total else 0
            label_p = Paragraph(
                f'{rank_tag(req["rank"])}  <b>{req["label"]}</b>  '
                f'<font size="7" color="#B02020"><b>{len(needs)} scouts</b></font>  '
                f'<font size="7" color="#6B7A9F">({pct}% of topic)</font>',
                S(f'rl_{req["key"][:12]}', fontName='Helvetica', fontSize=8.5, leading=12, leftIndent=6))
            text_p = Paragraph(req['text'],
                S(f'rt_{req["key"][:12]}', fontName='Helvetica-Oblique', fontSize=7.5,
                  textColor=MUTED, leading=11, leftIndent=14, spaceAfter=2))
            needs_p = Paragraph(
                '<b><font size="7" color="#6B7A9F">NEEDS: </font></b>' + scout_chips(needs),
                S(f'nc_{req["key"][:12]}', fontName='Helvetica', fontSize=7.5, leading=11,
                  leftIndent=14, spaceAfter=1))
            story.append(KeepTogether([label_p, text_p, needs_p, hr(0.3, BORDER, 3, 3)]))

        story.append(PageBreak())

    # ── SECTION 3: Scout Pages ────────────────────────────────────────────────
    story += [
        Paragraph('Section 3: Scout Requirements by Patrol',
            S('sec3', fontName='Helvetica-Bold', fontSize=15, textColor=DARK, leading=19, spaceAfter=3)),
        Paragraph("One page per scout. Topics ordered by BftB priority. "
                  "Rank initial: S=Scout · T=Tenderfoot · 2C=Second Class · 1C=First Class. "
                  "'Other' section lists requirements to complete independently.",
            S('sub3', fontName='Helvetica', fontSize=9, textColor=MUTED, leading=13, spaceAfter=10)),
        PageBreak(),
    ]

    patrols = ['Axolotl', 'Catfish', 'Shark']
    col_w = 2.95 * inch

    for patrol in patrols:
        pc = PATROL_C[patrol]
        pch = chex(pc)
        scouts_in = [(n, sd) for n, sd in scout_data.items() if sd['patrol'] == patrol]

        # ── Patrol priority ranking page ───────────────────────────────────────
        patrol_scores = calc_scores_for_patrol(group_data, patrol)
        patrol_total = sum(s['completions'] for s in patrol_scores)

        pat_hdr_tbl = Table([[
            Paragraph(f'<b>{patrol} Patrol</b>',
                S(f'ph_{patrol}', fontName='Helvetica-Bold', fontSize=20, textColor=WHITE, leading=24)),
            Paragraph('Topic Priority Ranking',
                S(f'phr_{patrol}', fontName='Helvetica-Bold', fontSize=11,
                  textColor=WHITE, leading=14, alignment=TA_RIGHT)),
        ]], colWidths=[3.5*inch, 2.7*inch])
        pat_hdr_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), pc),
            ('LEFTPADDING', (0,0), (-1,-1), 14), ('RIGHTPADDING', (0,0), (-1,-1), 14),
            ('TOPPADDING', (0,0), (-1,-1), 14), ('BOTTOMPADDING', (0,0), (-1,-1), 14),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))

        story.append(pat_hdr_tbl)
        story.append(sp(6))
        story.append(Paragraph(
            'Topics ranked by patrol-level BftB score — '
            'one session in a higher-ranked topic delivers more completions for this patrol.',
            S(f'psub_{patrol}', fontName='Helvetica', fontSize=9, textColor=MUTED, leading=13, spaceAfter=6)))

        if patrol_scores:
            p_hdr = ['#', 'Subject Area', 'Scouts\nReached', 'Teachable\nReqs',
                     'Wtd.\nCompletions', '% of Patrol\nWork', 'BftB\nScore']
            p_tdata = [p_hdr]
            for row_num, s in enumerate(patrol_scores, 1):
                pct = round(s['completions'] / patrol_total * 100, 1) if patrol_total else 0
                p_tdata.append([str(row_num), s['group'], str(s['scouts']),
                                str(s['active_reqs']), f'{s["completions"]:.1f}', f'{pct}%', str(s['bftb'])])
            pt = Table(p_tdata, colWidths=[0.28*inch, 2.2*inch, 0.7*inch, 0.75*inch, 0.82*inch, 0.72*inch, 0.63*inch])
            pts = TableStyle([
                ('BACKGROUND', (0,0), (-1,0), DARK), ('TEXTCOLOR', (0,0), (-1,0), WHITE),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'), ('FONTSIZE', (0,0), (-1,0), 7.5),
                ('ALIGN', (0,0), (-1,0), 'CENTER'),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, BG_ALT]),
                ('FONTNAME', (0,1), (-1,-1), 'Helvetica'), ('FONTSIZE', (0,1), (-1,-1), 9),
                ('ALIGN', (0,1), (0,-1), 'CENTER'), ('ALIGN', (2,1), (-1,-1), 'CENTER'),
                ('TEXTCOLOR', (6,1), (6,-1), GOLD), ('FONTNAME', (6,1), (6,-1), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 0.4, BORDER),
                ('TOPPADDING', (0,0), (-1,-1), 5), ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5),
            ])
            for r in range(1, min(4, len(p_tdata))):
                pts.add('BACKGROUND', (1,r), (1,r), HexColor('#FFF8E7'))
                pts.add('FONTNAME', (1,r), (1,r), 'Helvetica-Bold')
            pt.setStyle(pts)
            story.append(pt)
        else:
            story.append(Paragraph('✓ No outstanding requirements for this patrol.',
                S(f'pnone_{patrol}', fontName='Helvetica', fontSize=9, textColor=GREEN, leading=12)))

        story.append(PageBreak())

        for name, sd in scouts_in:
            rank = sd['rank']
            rc = chex(RANK_C.get(rank, MUTED))
            total = sd['total_outstanding']
            other_count = sd['total_other']

            # Scout page header
            hdr_data = [[
                Paragraph(f'<b>{name}</b>',
                    S(f'sn_{name[:8]}', fontName='Helvetica-Bold', fontSize=16, textColor=DARK, leading=20)),
                Paragraph(
                    f'<font color="{pch}" size="10"><b>{patrol} Patrol</b></font><br/>'
                    f'<font color="{rc}" size="9">{rank}</font>  '
                    f'<font size="8" color="#6B7A9F">· {total} topic reqs</font>  '
                    f'<font size="7.5" color="#9999BB">+ {other_count} other</font>',
                    S(f'si_{name[:8]}', fontName='Helvetica', fontSize=9, leading=13, alignment=TA_RIGHT)),
            ]]
            hdr_tbl = Table(hdr_data, colWidths=[3.2*inch, 3.0*inch])
            hdr_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), BG_CARD), ('LINEABOVE', (0,0), (-1,0), 3, pc),
                ('LEFTPADDING', (0,0), (-1,-1), 10), ('RIGHTPADDING', (0,0), (-1,-1), 10),
                ('TOPPADDING', (0,0), (-1,-1), 8), ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ]))

            # ── 2-column spatial grid ─────────────────────────────────────────
            topics_present = [(t, sd['topics'][t]) for t in TOPIC_ORDER if t in sd['topics']]

            def chip(req, parent_name):
                rrk = req['rank']
                rrc = chex(RANK_C.get(rrk, MUTED))
                rinit = RANK_INIT.get(rrk, '?')
                uid = f'ch_{parent_name[:4]}_{req["label"][:6]}'
                return Paragraph(
                    f'<font color="{rrc}" size="7">●</font> '
                    f'<font size="7.5">{req["label"]}</font>'
                    f'<font size="6" color="{rrc}"> {rinit}</font>',
                    S(uid, fontName='Helvetica', fontSize=7.5, leading=10, leftIndent=8))

            def build_topic_cell(tname, treqs):
                uid = f'tl_{name[:4]}_{tname[:6]}'
                lines = [Paragraph(
                    f'<font name="Helvetica-Bold" size="7" color="{chex(GOLD)}">{tname.upper()}</font>',
                    S(uid, fontName='Helvetica-Bold', fontSize=7, textColor=GOLD,
                      leading=9, spaceBefore=5, spaceAfter=2))]
                for req in treqs:
                    lines.append(chip(req, name))
                return lines

            # Balance columns by req count
            left_topics, right_topics = [], []
            lc, rc_ = 0, 0
            for t, reqs_ in topics_present:
                if lc <= rc_:
                    left_topics.append((t, reqs_)); lc += len(reqs_)
                else:
                    right_topics.append((t, reqs_)); rc_ += len(reqs_)

            def build_col(tlist):
                items = []
                for tname, treqs in tlist:
                    items.extend(build_topic_cell(tname, treqs))
                if not items:
                    items.append(Spacer(1, 1))
                return items

            left_col  = build_col(left_topics)
            right_col = build_col(right_topics)
            max_len = max(len(left_col), len(right_col))
            while len(left_col)  < max_len: left_col.append(Spacer(1, 1))
            while len(right_col) < max_len: right_col.append(Spacer(1, 1))

            grid_data = [[left_col[i], right_col[i]] for i in range(max_len)]
            grid_tbl = Table(grid_data, colWidths=[col_w, col_w])
            grid_tbl.setStyle(TableStyle([
                ('TOPPADDING',    (0,0), (-1,-1), 0),
                ('BOTTOMPADDING', (0,0), (-1,-1), 0),
                ('LEFTPADDING',   (0,0), (-1,-1), 6),
                ('RIGHTPADDING',  (0,0), (-1,-1), 6),
                ('VALIGN',        (0,0), (-1,-1), 'TOP'),
                ('LINEAFTER',     (0,0), (0,-1), 0.4, BORDER),
            ]))

            if not topics_present:
                grid_tbl = Paragraph('✓ No outstanding requirements!',
                    S(f'ad_{name[:8]}', fontName='Helvetica', fontSize=9, textColor=GREEN, leading=12))

            story.append(hdr_tbl)
            story.append(sp(6))
            story.append(grid_tbl)

            # ── Other requirements ────────────────────────────────────────────
            if sd['other']:
                story.append(sp(6))
                other_header = Table([[
                    Paragraph(
                        '<font name="Helvetica-Bold" size="7" color="#6B7A9F">OTHER</font>  '
                        '<font size="6.5" color="#9999BB">— complete independently (spirit, participation, service, parent/guardian)</font>',
                        S(f'oh_{name[:8]}', fontName='Helvetica', fontSize=7, textColor=MUTED, leading=11)),
                ]], colWidths=[col_w * 2])
                other_header.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,-1), BG_ALT),
                    ('LINEABOVE', (0,0), (-1,0), 1, BORDER),
                    ('LEFTPADDING', (0,0), (-1,-1), 8),
                    ('TOPPADDING', (0,0), (-1,-1), 4),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                ]))
                story.append(other_header)

                other_chips = []
                for oreq in sd['other']:
                    orank  = oreq['key'].split('|||')[0]
                    orrc   = chex(RANK_C.get(orank, MUTED))
                    orinit = RANK_INIT.get(orank, '?')
                    uid = f'or_{name[:4]}_{oreq["label"][:6]}'
                    other_chips.append(Paragraph(
                        f'<font color="{orrc}" size="7">○</font> '
                        f'<font size="7.5">{oreq["label"]}</font>'
                        f'<font size="6" color="{orrc}"> {orinit}</font>',
                        S(uid, fontName='Helvetica', fontSize=7.5, leading=10, leftIndent=8, spaceBefore=3)))

                left_o, right_o, lc, rco = [], [], 0, 0
                for item in other_chips:
                    if lc <= rco:
                        left_o.append(item); lc += 1
                    else:
                        right_o.append(item); rco += 1
                max_o = max(len(left_o), len(right_o), 1)
                while len(left_o)  < max_o: left_o.append(Spacer(1, 1))
                while len(right_o) < max_o: right_o.append(Spacer(1, 1))

                other_grid = Table([[left_o[i], right_o[i]] for i in range(max_o)],
                                   colWidths=[col_w, col_w])
                other_grid.setStyle(TableStyle([
                    ('TOPPADDING',    (0,0), (-1,-1), 0),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 0),
                    ('LEFTPADDING',   (0,0), (-1,-1), 6),
                    ('RIGHTPADDING',  (0,0), (-1,-1), 6),
                    ('VALIGN',        (0,0), (-1,-1), 'TOP'),
                    ('LINEAFTER',     (0,0), (0,-1), 0.4, BORDER),
                ]))
                story.append(other_grid)

            story.append(PageBreak())

    return story


def main():
    gd_path  = sys.argv[1] if len(sys.argv) > 1 else GROUP_DATA_IN
    sd_path  = sys.argv[2] if len(sys.argv) > 2 else SCOUT_DATA_IN
    out_path = sys.argv[3] if len(sys.argv) > 3 else PDF_OUT

    with open(gd_path) as f:  group_data = json.load(f)
    with open(sd_path) as f:  scout_data = json.load(f)

    story = build_story(group_data, scout_data)

    deco = PageDeco()
    doc = SimpleDocTemplate(
        out_path, pagesize=letter,
        leftMargin=0.55*inch, rightMargin=0.55*inch,
        topMargin=0.62*inch, bottomMargin=0.52*inch,
        title='Troop 930 Advancement Focus Analysis',
        author='Troop 930',
    )
    doc.build(story, onFirstPage=deco, onLaterPages=deco)
    print(f"PDF written: {out_path}")


if __name__ == '__main__':
    main()
