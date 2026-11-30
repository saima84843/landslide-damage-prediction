"""A one-page report of a checked place, as an HTML file that any browser can print to PDF."""
from html import escape

# Checked on government and official pages in November 2026
CONTACTS = [("999", "emergency"), ("16163", "fire"), ("1090", "warning"), ("333", "info")]

PAGE = """<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><title>{title}</title>
<style>
body {{font-family: "Nirmala UI", "Noto Sans Bengali", Arial, sans-serif; color: #1c2b24;
      max-width: 760px; margin: 24px auto; padding: 0 16px; line-height: 1.5;}}
h1 {{color: #123c2c; margin-bottom: 0;}}
.alert {{border-left: 10px solid {colour}; background: {soft}; padding: 12px 18px;
        border-radius: 10px; -webkit-print-color-adjust: exact; print-color-adjust: exact;}}
.alert h2 {{color: {colour}; margin: 0;}}
table {{border-collapse: collapse; width: 100%;}}
th, td {{border: 1px solid #bbb; padding: 6px 8px; text-align: left;}}
.small {{font-size: .85rem; color: #555;}}
button {{padding: 8px 18px;}}
@media print {{button {{display: none;}} body {{margin: 0 auto;}}}}
</style></head><body>
<button onclick="window.print()">{print_button}</button>
{body}
</body></html>"""


def table(header, rows):
    line = lambda cells, tag: "<tr>" + "".join(
        f"<{tag}>{escape(str(cell))}</{tag}>" for cell in cells) + "</tr>"
    return "<table>" + line(header, "th") + "".join(line(row, "td") for row in rows) + "</table>"


def build_report(result, T, comparison, reasons, colour, soft, when):
    level = result["level"]
    title, message, advice = T["alert"][level]
    parts = [
        f"<h1>{escape(T['report_title'])}</h1>",
        f"<p class='small'>{escape(T['subtitle'])}</p>",
        f"<p><b>{T['checked']}:</b> {result['lat']:.5f}, {result['lon']:.5f}<br>"
        f"<b>{T['report_date']}:</b> {when:%Y-%m-%d %H:%M}</p>",
        f"<div class='alert'><h2>{escape(title)}</h2>"
        f"<p><b>{T['susceptibility']}: {T['levels'][level]}</b> · {T['score']}: "
        f"{result['score']:.0%}<br>{escape(message)}</p><ul>"
        + "".join(f"<li>{escape(line)}</li>" for line in advice) + "</ul></div>"]
    if result["nearest"] > 3000:
        parts.append(f"<p><b>{escape(T['far'].format(km=result['nearest'] / 1000))}</b></p>")
    parts.append(f"<h3>{T['reasons']}</h3><ul>" + "".join(
        f"<li>{mark} {escape(text)} <i>{escape(meaning)}</i></li>"
        for mark, text, meaning in reasons)
        + f"</ul><p class='small'>{escape(T['reasons_note'])}</p>")
    parts.append(f"<h3>{T['rain']}</h3>")
    rain = result["rain"]
    if rain is None or all(value is None for value in rain["totals"].values()):
        parts.append(f"<p>{T['rain_failed']}</p>")
    else:
        parts.append(table([T["hours"][h] for h in rain["totals"]],
                           [["-" if v is None else f"{v:.1f} mm" for v in rain["totals"].values()]]))
        if rain["exceeded"]:
            parts.append(f"<p><b>{T['rain_high'] if level == 'High' else T['rain_alert']}</b></p>")
        elif any(value is None for value in rain["totals"].values()):
            parts.append(f"<p>{T['rain_failed']}</p>")
        else:
            parts.append(f"<p>{T['rain_ok']}</p>")
        note = T["rain_note"].split("[")[0]
        parts.append(f"<p class='small'>{escape(note)}Weather data by Open-Meteo.com</p>")
    parts += [f"<h3>{T['why']}</h3>",
              table(comparison.columns, comparison.values.tolist()),
              f"<p class='small'>{escape(T['why_note'])}</p>",
              f"<h3>{T['help']}</h3>",
              table(T["help_columns"], [[number, T["contacts"][key]] for number, key in CONTACTS]),
              f"<hr><p class='small'>{escape(T['report_note'])} {escape(T['footer'])}<br>"
              "Map and road data © OpenStreetMap contributors.</p>"]
    return PAGE.format(lang=T["code"], title=escape(T["report_title"]), colour=colour,
                       soft=soft, print_button=T["print"], body="\n".join(parts))
