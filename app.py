"""Streamlit dashboard: python -m streamlit run app.py"""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import folium
import joblib
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import area
import services
from evaluate import risk_level
from explain import explain
from prepare import columns, load_data, usable
from report import CONTACTS, build_report
from text import TEXT

STYLE = {"High": ("#d7301f", "#fdecea", "🚨"),
         "Medium": ("#b7791f", "#fff6db", "⚠️"),
         "Low": ("#1e7d3c", "#e8f6ec", "✅")}
EXAMPLES = [None, (22.42464, 91.79171), (22.48070, 91.80621)]
LAT = (20.75, 23.75)
LON = (91.45, 92.65)

st.set_page_config(page_title="Landslide Susceptibility", page_icon="⛰️", layout="wide")
top, picker_box = st.columns([5, 1.3], vertical_alignment="center")
with picker_box:
    language = st.radio("Language / ভাষা", list(TEXT), horizontal=True, key="language")
T = TEXT[language]
st.markdown("<style>" + """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Bengali:wght@400;500;600;700&display=swap');
.stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp button,
.stApp input, .stApp textarea, .stApp td, .stApp th {font-family: 'Inter', 'Noto Sans Bengali', 'Segoe UI', sans-serif;}
footer, [data-testid="stDeployButton"], #MainMenu {visibility: hidden; display: none;}
.block-container {padding-top: 1.2rem; max-width: 100%; padding-left: 2.5rem; padding-right: 2.5rem;}
.hero {background: linear-gradient(120deg, #0f3326, #1f6b4d 60%, #2f8a63); color: white;
       padding: 20px 30px; border-radius: 18px; margin-bottom: 4px;
       box-shadow: 0 4px 16px rgba(15, 51, 38, .25);}
.hero h1 {color: white; font-size: 1.65rem; font-weight: 700; letter-spacing: -.01em; margin: 0; padding: 0;}
.hero p {margin: 6px 0 0 0; opacity: .88; font-size: .98rem;}
.hero .mark {display: inline-block; width: 10px; height: 26px; border-radius: 3px; margin-right: 12px;
             vertical-align: -4px; background: linear-gradient(#2e9d4f 0 33%, #f2c200 33% 66%, #d7301f 66%);}
.pill {display: inline-block; padding: 4px 14px; border-radius: 999px; color: white; font-weight: 600;
       font-size: .85rem; letter-spacing: .02em; margin-bottom: 8px;}
.score {display: flex; align-items: baseline; gap: 10px; margin: 6px 0 2px 0;}
.score b {font-size: 2.6rem; line-height: 1; font-weight: 700;}
.score span {color: #5b6b63; font-size: .95rem;}
.scale {display: flex; justify-content: space-between; font-size: .78rem; color: #5b6b63; margin: -18px 0 14px 0;}
.scale span {width: 33.3%; text-align: center;}
.empty {border: 1.5px dashed #b9c9bf; border-radius: 14px; padding: 28px 20px; text-align: center;
        color: #5b6b63; background: #f7faf8;}
[data-testid="stAppViewContainer"] {background: #eef3ef;}
[data-testid="stVerticalBlockBorderWrapper"] {background: white; border-radius: 16px;
    box-shadow: 0 2px 10px rgba(18, 60, 44, .08);}
[data-testid="stMetric"] {background: #f4f8f5; border-radius: 12px; padding: 10px 14px;}
[data-testid="stMetricValue"] {font-size: 1.7rem;}
.stTabs [data-baseweb="tab"] {font-size: 1.05rem; padding: 10px 18px;}
.alert {border-radius: 14px; padding: 16px 20px; border-left: 6px solid; margin-bottom: 12px;
        color: #1c2b24;}
.alert h2 {margin: 0; padding: 0; font-size: 1.25rem; font-weight: 700;}
.alert ul {margin-bottom: 0;}
.bar {position: relative; height: 16px; border-radius: 8px; margin: 8px 0 26px 0;
      background: linear-gradient(90deg, #2e9d4f 0 33.3%, #f2c200 33.3% 66.6%, #d7301f 66.6%);}
.pin {position: absolute; top: -6px; width: 6px; height: 28px; margin-left: -3px;
      background: #111; border: 1px solid white; border-radius: 3px;}
""" + "</style>", unsafe_allow_html=True)
top.markdown(f"""
<div class="hero">
  <h1><span class="mark"></span>{T["title"]}</h1>
  <p>{T["subtitle"]}</p>
</div>
""", unsafe_allow_html=True)

if not Path("model.joblib").exists():
    st.error("model.joblib not found. Run first: python select_model.py")
    st.stop()


@st.cache_resource
def load_model():
    return joblib.load("model.joblib")


@st.cache_resource(show_spinner="Reading the road map...")
def load_trees():
    import location
    return location.road_tree(), location.landslide_tree()


@st.cache_data
def typical():
    return services.typical_values(load_data())


@st.cache_data(ttl=86400, show_spinner=False)
def search(name, code):
    return services.search_place(name, code)


@st.cache_data(ttl=1800, show_spinner=False)
def forecast(lat, lon):
    return services.rain_forecast(lat, lon)


@st.cache_data(show_spinner=False)
def grid_shapes(changed):
    """`changed` is the file time, so a new map file is read again."""
    return area.squares(pd.read_csv("results/area_map.csv"))


@st.cache_data(ttl=1800, show_spinner=False)
def predict(lat, lon):
    """Everything needed to show one result."""
    import location
    row, nearest = location.location_features(lat, lon, *load_trees())
    result = {"lat": lat, "lon": lon, "nearest": nearest, "level": None, "rain": None}
    if usable(row).iloc[0]:
        score = float(load_model().predict_proba(row[columns()])[0, 1])
        result.update(score=score, level=risk_level(score),
                      values={name: float(row[name].iloc[0]) for name in
                              ["slope", "elevation", "road_distance", "ndvi",
                               "height_above_drainage"]})
        try:
            result["rain"] = forecast(round(lat, 3), round(lon, 3))
        except Exception:
            pass  # the susceptibility result is still shown
    return result


def show(result, mid, end):
    if result["level"] is None:
        mid.info(T["water"])
        return
    level = result["level"]
    colour, soft, icon = STYLE[level]
    title, message, advice = T["alert"][level]
    with mid:
        if result["nearest"] > 3000:
            st.warning(T["far"].format(km=result["nearest"] / 1000))
        items = "".join(f"<li>{line}</li>" for line in advice)
        st.markdown(
            f"<div class='alert' style='background:{soft};border-color:{colour}'>"
            f"<span class='pill' style='background:{colour}'>{T['levels'][level]}</span>"
            f"<h2 style='color:{colour}'>{title}</h2>"
            f"<p style='margin:6px 0'>{message}</p>"
            f"<ul>{items}</ul></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='score'><b style='color:{colour}'>{result['score']:.0%}</b>"
                    f"<span>{T['score']}</span></div>", unsafe_allow_html=True)
        labels = "".join("<span>" + T["levels"][name] + "</span>" for name in ("Low", "Medium", "High"))
        st.markdown(f"<div class='bar'><div class='pin' style='left:{result['score']:.1%}'></div></div>"
                    f"<div class='scale'>{labels}</div>", unsafe_allow_html=True)
        reasons = explain(result["values"], typical(), T)
        st.markdown(f"#### {T['reasons']}")
        for mark, text, meaning in reasons:
            st.markdown(f"{mark} {text} *{meaning}*")
        st.caption(T["reasons_note"])

    with end:
        show_rain(result)
        comparison = comparison_table(result["values"])
        show_comparison(comparison)
        st.caption(f"{T['checked']}: {result['lat']:.5f}, {result['lon']:.5f}")
        now = datetime.now(ZoneInfo("Asia/Dhaka"))
        st.download_button(
            T["download"],
            build_report(result, T, comparison, reasons, colour, soft, now).encode("utf-8"),
            file_name=f"landslide_report_{result['lat']:.4f}_{result['lon']:.4f}.html",
            mime="text/html", use_container_width=True)
        st.caption(T["download_hint"])


def show_rain(result):
    st.markdown(f"#### {T['rain']}")
    rain = result["rain"]
    if rain is None or all(value is None for value in rain["totals"].values()):
        st.info(T["rain_failed"])
        return
    for box, (hours, value) in zip(st.columns(3), rain["totals"].items()):
        text = "-" if value is None else f"{value:.1f} mm" if value < 10 else f"{value:.0f} mm"
        box.metric(T["hours"][hours], text)
    if rain["exceeded"]:
        st.error(T["rain_high"] if result["level"] == "High" else T["rain_alert"])
    elif any(value is None for value in rain["totals"].values()):
        st.info(T["rain_failed"])
    else:
        st.info(T["rain_ok"])
    daily = rain["daily"].dropna()
    if daily.max() > 0:  # an all-zero chart only shows an empty axis
        st.caption(T["daily"])
        st.bar_chart(pd.DataFrame({"mm": daily.values}, index=daily.index.strftime("%m-%d")), height=180)
    st.caption(T["rain_note"])


def comparison_table(values):
    middle = typical()
    rows = []
    for name, label in T["features"].items():
        digits = 2 if name == "ndvi" else 0
        rows.append([label] + [f"{v:.{digits}f}" for v in
                               (values[name], middle.loc[1, name], middle.loc[0, name])])
    return pd.DataFrame(rows, columns=T["columns"])


def show_comparison(table):
    with st.expander(f"📋 {T['why']}"):
        st.dataframe(table, hide_index=True, use_container_width=True)
        st.caption(T["why_note"])


def show_help():
    with st.expander(T["help"], expanded=True):
        for number, key in CONTACTS:
            st.markdown(f"**[{number}](tel:{number})** · {T['contacts'][key]}")


# A map click or an example fills the boxes before they are drawn
state = st.session_state
state.setdefault("lat", 22.42464)
state.setdefault("lon", 91.79171)
if "picked" in state:
    state.lat, state.lon = state.pop("picked")


# Lists get one key per language, so a label from one language is never read in the other
EXAMPLE_KEY, CHOICE_KEY = f"example_{language}", f"choice_{language}"


def use_example():
    if EXAMPLES[state[EXAMPLE_KEY]]:
        state.lat, state.lon = EXAMPLES[state[EXAMPLE_KEY]]


def use_search():
    if state[CHOICE_KEY] is not None:
        _, state.lat, state.lon = state.found[state[CHOICE_KEY]]


check, risk_map, about = st.tabs(T["tabs"])

with check:
    left, mid, end = st.columns([1.05, 1, 1.05], gap="medium")
    left_box = left.container(border=True)
    mid_box = mid.container(border=True)
    end_box = end.container(border=True)
    with left_box:
        st.markdown(f"#### {T['choose']}")
        st.caption(T["hint"])
        with st.form("search_form", border=False):
            box, button = st.columns([4, 1], vertical_alignment="bottom")
            name = box.text_input(T["search"], placeholder=T["search_hint"])
            asked = button.form_submit_button(T["search_button"], use_container_width=True)
        if asked and name.strip():
            state.pop(CHOICE_KEY, None)
            try:
                state.found = search(name.strip(), "bn" if language == "বাংলা" else "en")
                if not state.found:
                    st.warning(T["not_found"])
            except Exception:
                state.found = []
                st.warning(T["search_failed"])
        if state.get("found"):
            st.selectbox(T["found"], range(len(state.found)), index=None, key=CHOICE_KEY,
                         format_func=lambda i: state.found[i][0], placeholder=T["pick"],
                         on_change=use_search)
        st.selectbox(T["examples"], range(len(EXAMPLES)), key=EXAMPLE_KEY,
                     format_func=lambda i: T["example_names"][i], on_change=use_example)
        first, second = st.columns(2)
        first.number_input(T["lat"], *LAT, key="lat", step=0.001, format="%.5f")
        second.number_input(T["lon"], *LON, key="lon", step=0.001, format="%.5f")
        pressed = st.button(T["check"], type="primary", use_container_width=True)
        picker = folium.Map(location=[state.lat, state.lon], zoom_start=11)
        folium.CircleMarker([state.lat, state.lon], radius=9, color="black", weight=3,
                            fill=True, fill_color="red", fill_opacity=0.9).add_to(picker)
        clicked = st_folium(picker, height=380, use_container_width=True,
                            returned_objects=["last_clicked"], key="picker")
        click = (clicked or {}).get("last_clicked")
        if click and click != state.get("last_click"):
            state.last_click = click
            if LAT[0] <= click["lat"] <= LAT[1] and LON[0] <= click["lng"] <= LON[1]:
                state.picked = (round(click["lat"], 5), round(click["lng"], 5))
                state.pop("result", None)
                st.rerun()
            else:
                st.toast(T["outside"])
    with mid_box:
        st.markdown(f"#### {T['result']}")
        if pressed:
            state.pop("result", None)
            try:
                with st.spinner(T["loading"]):
                    state.result = predict(state.lat, state.lon)
            except (Exception, SystemExit) as error:
                st.error(f"{T['failed']}\n\n{error}")
        result = state.get("result")
        if result and (result["lat"], result["lon"]) == (state.lat, state.lon):
            show(result, mid_box, end_box)
        else:
            st.markdown(f"<div class='empty'>{T['start']}</div>", unsafe_allow_html=True)
    with end_box:
        show_help()

with risk_map:
    grid_path = Path("results/area_map.csv")
    kind = st.radio(T["map_kind"], [0, 1], format_func=lambda i: T["map_kinds"][i],
                    horizontal=True, key=f"map_kind_{language}")
    path = Path("results/point_risk.csv")
    if kind == 0 and not grid_path.exists():
        st.info(T["no_area"])
    elif kind == 0:
        chosen = st.multiselect(T["show"], list(STYLE), default=list(STYLE),
                                format_func=lambda level: T["levels"][level],
                                key=f"area_levels_{language}")
        shapes = grid_shapes(grid_path.stat().st_mtime)
        shapes = shapes[shapes.level.isin(chosen)]
        if len(shapes):
            st.pydeck_chart(area.deck(shapes, T["levels"], T["score"]), height=620)
        else:
            st.info(T["one_level"])
        st.warning(T["area_note"])
    elif not path.exists():
        st.info(T["no_map"])
    else:
        points = pd.read_csv(path)
        counts = points.level.value_counts()
        for box, level in zip(st.columns(3), STYLE):
            share = points[points.level == level].landslide.mean()
            box.metric(f"{STYLE[level][2]} {T['levels'][level]}",
                       f"{counts.get(level, 0)} {T['places']}",
                       T["recorded"].format(share=share), delta_color="off")
        chosen = st.multiselect(T["show"], list(STYLE), default=list(STYLE),
                                format_func=lambda level: T["levels"][level],
                                key=f"levels_{language}")
        # st.map is used here: a folium map drawn inside a hidden tab opens in the wrong place
        colours = {"High": "#d7301f", "Medium": "#f2c200", "Low": "#2e9d4f"}
        shown = points[points.level.isin(chosen)]
        if len(shown):
            st.map(shown.assign(colour=shown.level.map(colours)), latitude="lat",
                   longitude="lon", color="colour", size=250, height=520)
        else:
            st.info(T["one_level"])
        st.caption(T["map_note"])

with about:
    st.markdown(T["about"])

st.divider()
st.caption(T["footer"])
