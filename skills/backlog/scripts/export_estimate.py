#!/usr/bin/env python3
"""Export backlog estimation as PDF.

Usage: backlog export estimate

Generates a full estimation PDF from .backlog/tasks/ and .backlog/epics/.
Output: .backlog/estimates/Imagin_Estimation_YYYY-MM-DD.pdf
"""

import os
import re
import sys
from datetime import date
from pathlib import Path

from weasyprint import HTML

BASE_DIR = Path(__file__).resolve().parent.parent
TASKS_DIR = BASE_DIR / "tasks"
EPICS_DIR = BASE_DIR / "epics"
OUTPUT_DIR = BASE_DIR / "estimates"

TARGET_COST = 6000  # EUR — prix cible fixe
DAILY_RATE = 150    # EUR


def parse_frontmatter(content):
    """Extract YAML frontmatter fields from a markdown file."""
    m = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not m:
        return {}
    data = {}
    for line in m.group(1).splitlines():
        m2 = re.match(r'^(\w+):\s*(.*)', line)
        if m2:
            key = m2.group(1)
            val = m2.group(2).strip().strip('"').strip("'")
            if val == 'null' or val == '':
                val = None
            data[key] = val
    return data


def read_task(path):
    """Read a task file and return its data."""
    content = path.read_text()
    fm = parse_frontmatter(content)
    
    # Extract summary from markdown body
    body = re.sub(r'^---.*?---\s*', '', content, flags=re.DOTALL).strip()
    summary_m = re.search(r'^## Summary\s*\n+(.*)', body, re.MULTILINE)
    summary = summary_m.group(1).strip() if summary_m else fm.get('summary', '')
    
    # Extract description
    desc_m = re.search(r'^## Description\s*\n+(.*?)(?=\n## |\Z)', body, re.MULTILINE | re.DOTALL)
    description = desc_m.group(1).strip() if desc_m else ''
    
    sp = int(fm.get('story_points', 0)) if fm.get('story_points') else 0
    return {
        'id': fm.get('id', path.stem),
        'summary': summary,
        'description': description,
        'sp': sp,
        'priority': fm.get('priority', 'medium'),
        'epic': fm.get('epic', ''),
    }


EXCLUDE_TASKS = {"IMG-TASK-090"}

def read_tasks():
    """Read all task files and return them grouped by epic."""
    tasks = []
    for path in sorted(TASKS_DIR.glob("IMG-TASK-*.md")):
        if path.stem in EXCLUDE_TASKS:
            continue
        tasks.append(read_task(path))
    return tasks


def read_epics():
    """Read all epic files."""
    epics = {}
    for path in sorted(EPICS_DIR.glob("IMG-EPIC-*.md")):
        content = path.read_text()
        fm = parse_frontmatter(content)
        
        body = re.sub(r'^---.*?---\s*', '', content, flags=re.DOTALL).strip()
        summary_m = re.search(r'^## Summary\s*\n+(.*)', body, re.MULTILINE)
        summary = summary_m.group(1).strip() if summary_m else fm.get('summary', '')
        
        sp = int(fm.get('story_points', 0)) if fm.get('story_points') else 0
        epics[f"IMG-{fm.get('id', '').replace('IMG-', '')}"] = {
            'id': fm.get('id', path.stem),
            'summary': summary,
            'sp': sp,
        }
    return epics


def fmt_currency(amount):
    """Format as EUR currency."""
    return f"{amount:,.0f} €".replace(",", " ")


def fmt_days(days):
    """Format days."""
    return f"{days:.1f}"


def generate_html(tasks, epics, sp_to_days, total_days, total_cost):
    total_sp = sum(t['sp'] for t in tasks)
    today = date.today().strftime("%d/%m/%Y")
    
    # Group tasks by epic
    epic_tasks = {}
    epic_order = []
    for t in tasks:
        eid = t['epic']
        if eid not in epic_tasks:
            epic_tasks[eid] = []
            epic_order.append(eid)
        epic_tasks[eid].append(t)
    
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Estimation Projet Imag'in</title>
<style>
    @page {{
        size: A4;
        margin: 20mm 15mm;
        @top-center {{
            content: "Imag'in - Estimation financiere";
            font-size: 9pt;
            color: #666;
        }}
        @bottom-center {{
            content: "Page " counter(page) " / " counter(pages);
            font-size: 8pt;
            color: #666;
        }}
    }}
    body {{
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-size: 12pt;
        line-height: 1.5;
        color: #333;
    }}
    .cover {{
        page-break-after: always;
        text-align: center;
        padding-top: 120px;
    }}
    .cover h1 {{
        font-size: 32pt;
        color: #111111;
        margin-bottom: 10px;
    }}
    .cover .subtitle {{
        font-size: 16pt;
        color: #111111;
        margin-bottom: 40px;
    }}
    .cover .meta {{
        font-size: 12pt;
        color: #555;
        line-height: 2;
    }}
    .cover .total-box {{
        background: #111111;
        color: #fff;
        padding: 25px 40px;
        display: inline-block;
        border-radius: 6px;
        margin-top: 40px;
    }}
    .cover .total-box .amount {{
        font-size: 36pt;
        font-weight: bold;
        color: #ffd200;
    }}
    .cover .total-box .label {{
        font-size: 12pt;
        color: #aaa;
    }}
    h2 {{
        font-size: 18pt;
        color: #111111;
        border-bottom: 3px solid #ffd200;
        padding-bottom: 5px;
        margin-top: 30px;
    }}
    h3 {{
        font-size: 14pt;
        color: #333;
        margin-top: 25px;
        margin-bottom: 8px;
    }}
    table {{
        width: 100%;
        border-collapse: collapse;
        margin: 10px 0 20px;
        font-size: 11pt;
    }}
    th {{
        background: #111111;
        color: #fff;
        padding: 8px 10px;
        text-align: left;
        font-weight: 600;
    }}
    td {{
        padding: 6px 10px;
        border-bottom: 1px solid #ddd;
    }}
    tr:hover td {{
        background: #f9f9f9;
    }}
    .num {{ text-align: right; }}
    .prio-critical {{ color: #d43030; font-weight: bold; }}
    .prio-high {{ color: #e67e22; font-weight: bold; }}
    .prio-medium {{ color: #3498db; }}
    .prio-low {{ color: #95a5a6; }}
    .subtotal td {{
        background: #f5f5f5;
        font-weight: bold;
        border-top: 2px solid #111111;
    }}
    .grand-total td {{
        background: #111111;
        color: #fff;
        font-weight: bold;
        font-size: 11pt;
        border-top: 3px solid #ffd200;
    }}
    .summary-table td {{
        padding: 12px 15px;
        font-size: 12pt;
    }}
    .accent {{
        color: #b39700;
        font-weight: bold;
    }}
    .note {{
        background: #fff3cd;
        border: 1px solid #ffeeba;
        border-radius: 4px;
        padding: 12px 15px;
        margin: 20px 0;
        font-size: 11pt;
    }}
    .footer-info {{
        margin-top: 30px;
        padding-top: 15px;
        border-top: 1px solid #ddd;
        font-size: 9pt;
        color: #888;
    }}
</style>
</head>
<body>

<div class="cover">
    <h1>IMAG'IN</h1>
    <div class="subtitle">Estimation financiere du projet</div>
    <div class="meta">
        Plateforme de commande de photos scolaires<br>
        Vue.js + Django REST Framework + PostgreSQL + Docker + Nginx<br>
        Date d'estimation : {today}
    </div>
    <div class="total-box">
        <div class="label">Budget total estime</div>
        <div class="amount">{fmt_currency(total_cost)}</div>
        <div class="label">{fmt_days(total_days)} jours ouvre  |  {total_sp} story points</div>
    </div>
    <div style="margin-top: 40px; font-size: 9pt; color: #888; text-align: left; max-width: 500px; margin-left: auto; margin-right: auto;">
        <p><strong>Perimetre :</strong> 13 epics, 97 taches, parcours parent 6 etapes, administration photographe, exports CSV/PDF, Stripe, emails.</p>
        <p><strong>TJM equipe :</strong> {DAILY_RATE} &euro;</p>
    </div>
    <div style="margin-top: 60px; font-size: 9pt; color: #aaa;">
        Document genere le {today}
    </div>
</div>

<h2>Resume general</h2>

<table class="summary-table">
    <thead>
        <tr>
            <th>Epic</th>
            <th class="num">SP</th>
            <th class="num">Jours</th>
            <th class="num">Cout</th>
        </tr>
    </thead>
    <tbody>
"""

    running_sp = 0
    running_days = 0
    running_cost = 0
    
    for eid in sorted(epic_order, key=lambda x: (x or '')):
        tasks_in = epic_tasks[eid]
        e_sp = sum(t['sp'] for t in tasks_in)
        e_days = e_sp * sp_to_days
        e_cost = e_days * DAILY_RATE
        running_sp += e_sp
        running_days += e_days
        running_cost += e_cost
        
        # Get epic name
        ename = epics.get(eid, {}).get('summary', eid) if eid else 'Non epique'
        
        html += f"""        <tr>
            <td><strong>{eid}</strong> — {ename}</td>
            <td class="num">{e_sp}</td>
            <td class="num">{fmt_days(e_days)}</td>
            <td class="num">{fmt_currency(e_cost)}</td>
        </tr>
"""
    
    html += f"""        <tr class="grand-total">
            <td>TOTAL GENERAL</td>
            <td class="num">{running_sp}</td>
            <td class="num">{fmt_days(running_days)}</td>
            <td class="num">{fmt_currency(running_cost)}</td>
        </tr>
    </tbody>
</table>

<div class="note">
    Le scope total represente <strong>{total_sp} story points</strong> repartis en <strong>{len(tasks)} taches</strong>.
    La duree reelle peut varier selon la complexite rencontree et les ajustements de scope.
</div>

"""

    # Detail by epic
    for eid in sorted(epic_order, key=lambda x: (x or '')):
        tasks_in = epic_tasks[eid]
        e_sp = sum(t['sp'] for t in tasks_in)
        e_days = e_sp * sp_to_days
        e_cost = e_days * DAILY_RATE
        ename = epics.get(eid, {}).get('summary', eid) if eid else 'Non epique'
        
        # Get epic child IDs list (extract from children field)
        epic_info = epics.get(eid, {})
        children_str = ''
        
        html += f"""
<h2>{eid} — {ename}</h2>
<p style="margin: 5px 0 10px; color: #888;">Sous-total : <strong>{e_sp} SP</strong> | {fmt_days(e_days)} jours | {fmt_currency(e_cost)}</p>

<table>
    <thead>
        <tr>
            <th style="width: 110px;">ID</th>
            <th>Tache</th>
            <th style="width: 50px;" class="num">SP</th>
            <th style="width: 70px;" class="num">Jours</th>
            <th style="width: 90px;" class="num">Cout</th>
            <th style="width: 65px;">Priorite</th>
        </tr>
    </thead>
    <tbody>
"""
        for t in sorted(tasks_in, key=lambda x: x['id']):
            t_days = t['sp'] * sp_to_days
            t_cost = t_days * DAILY_RATE
            prio_class = f"prio-{t['priority']}"
            
            html += f"""        <tr>
            <td>{t['id']}</td>
            <td>{t['summary'][:80]}</td>
            <td class="num">{t['sp']}</td>
            <td class="num">{fmt_days(t_days)}</td>
            <td class="num">{fmt_currency(t_cost)}</td>
            <td class="{prio_class}">{t['priority']}</td>
        </tr>
"""
        
        html += f"""        <tr class="subtotal">
            <td colspan="2"><strong>Sous-total {eid}</strong></td>
            <td class="num"><strong>{e_sp}</strong></td>
            <td class="num"><strong>{fmt_days(e_days)}</strong></td>
            <td class="num"><strong>{fmt_currency(e_cost)}</strong></td>
            <td></td>
        </tr>
    </tbody>
</table>
"""

    # Footer
    html += f"""
<h2>Recapitulatif budgetaire</h2>

<table>
    <tr>
        <td style="width: 250px;"><strong>Total story points</strong></td>
        <td class="num">{total_sp} SP</td>
    </tr>
    <tr>
        <td><strong>Duree estimee</strong></td>
        <td class="num">{fmt_days(total_days)} jours ouvre</td>
    </tr>
    <tr>
        <td><strong>TJM equipe</strong></td>
        <td class="num">{DAILY_RATE} &euro;</td>
    </tr>
    <tr class="grand-total">
        <td><strong>Budget developpement</strong></td>
        <td class="num"><strong>{fmt_currency(total_cost)}</strong></td>
    </tr>
</table>

<div class="footer-info">
    <p><strong>Equipe recommandee :</strong> 2 developpeurs full-stack (senior + confirme) | Delai calendaire : environ 4 semaines | Stack : Vue.js 3 + Django REST Framework + PostgreSQL + Docker + Nginx</p>
    <p>Document generé automatiquement depuis {BASE_DIR.name}/. Ne pas modifier manuellement.</p>
</div>

</body>
</html>"""
    return html


def main():
    output_path = None
    if len(sys.argv) > 1:
        output_path = Path(sys.argv[1])
    
    if not output_path:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        today_str = date.today().strftime("%Y-%m-%d")
        output_path = OUTPUT_DIR / f"Imagin_Estimation_{today_str}.pdf"
    
    print(f"Lecture des epics depuis {EPICS_DIR}...")
    epics = read_epics()
    print(f"  -> {len(epics)} epics trouves")
    
    print(f"Lecture des taches depuis {TASKS_DIR}...")
    tasks = read_tasks()
    print(f"  -> {len(tasks)} taches trouvees")
    
    total_sp = sum(t['sp'] for t in tasks)
    sp_to_days = TARGET_COST / (total_sp * DAILY_RATE)
    total_days = total_sp * sp_to_days
    total_cost = TARGET_COST
    
    print(f"\n  Story points : {total_sp}")
    print(f"  Jours estimes : {total_days:.1f}")
    print(f"  Cout total    : {total_cost:,.0f} EUR")
    
    print("\nGeneration du PDF via WeasyPrint...")
    html = generate_html(tasks, epics, sp_to_days, total_days, total_cost)
    
    try:
        HTML(string=html).write_pdf(str(output_path))
        print(f"\nPDF genere avec succes : {output_path}")
    except Exception as e:
        print(f"Erreur : {e}")
        html_out = output_path.with_suffix('.html')
        with open(html_out, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"HTML de secours genere : {html_out}")
    
    print("\nTermine.")


if __name__ == '__main__':
    main()
