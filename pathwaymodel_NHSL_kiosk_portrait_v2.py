import ast
import hashlib
import html
import io
import sys
import types
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import streamlit as st

st.set_page_config(
    page_title="NHS Lanarkshire Breathlessness Pathway Modelling",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).parent
CORE_FILE = ROOT / "pathwaymodel_NHSL_kiosk_compare.py"

COLOURS = {
    "Admin": "#C9A227",
    "Speciality Consultant": "#D98236",
    "GP": "#BF6389",
    "Speciality Nurse": "#20A58C",
    "Nurse coordinator": "#087F8C",
    "GP nurse": "#668E38",
    "Technician": "#3C88B5",
    "Rehab nurse": "#66A68F",
    "Respiratory Physio": "#8B75A8",
}

DESCRIPTIONS = {
    "Breathlessness MDT onboarding":
        "The nurse coordinator brings the patient into the MDT pathway.",
    "MDT review":
        "Respiratory and cardiology consultants review the case with a nurse coordinator.",
    "Patient follow-up":
        "The nurse coordinator follows up with the patient after review.",
}


def load_backend():
    """Load the model helpers without running the old screen."""
    source = CORE_FILE.read_text(encoding="utf-8-sig")
    module_name = "_portrait_core_" + hashlib.sha256(
        source.encode()
    ).hexdigest()[:12]

    if module_name not in sys.modules:
        wanted = {
            "get_models",
            "build_positions",
            "mdt_band",
            "mdt_roles",
            "mdt_group",
            "mdt_grouped_costs",
            "mdt_baseline",
            "mdt_scenario",
            "mdt_total",
            "mdt_image",
            "mdt_overlay_sign",
            "mdt_diagram",
        }

        tree = ast.parse(source)
        selected = []

        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                selected.append(node)

            elif (
                isinstance(node, ast.FunctionDef)
                and node.name in wanted
            ):
                selected.append(node)

            elif isinstance(node, ast.Assign):
                names = {
                    item.id
                    for target in node.targets
                    for item in ast.walk(target)
                    if isinstance(item, ast.Name)
                }
                if names and all(
                    name.startswith("MDT_") for name in names
                ):
                    selected.append(node)

        found = {
            node.name
            for node in selected
            if isinstance(node, ast.FunctionDef)
        }
        missing = wanted - found

        if missing:
            raise ValueError(
                "The comparison file is missing these model helpers: "
                + ", ".join(sorted(missing))
            )

        module = types.ModuleType(module_name)
        module.__file__ = str(CORE_FILE)
        sys.modules[module_name] = module

        try:
            exec(
                compile(
                    ast.Module(
                        body=selected,
                        type_ignores=[],
                    ),
                    str(CORE_FILE),
                    "exec",
                ),
                module.__dict__,
            )
        except Exception:
            sys.modules.pop(module_name, None)
            raise

    core = sys.modules[module_name]
    core.MDT_COLOURS = COLOURS.copy()
    return core


def reset_demo():
    st.session_state.portrait_pathway = "Test of change"
    st.session_state.portrait_choices = {
        name: {
            activity: "Original"
            for activity in st.session_state.portrait_activity_names
        }
        for name in ("Test of change", "Potential pathway")
    }


def choose_pathway(name):
    st.session_state.portrait_pathway = name


def choose_time(activity, preset):
    name = st.session_state.portrait_pathway
    st.session_state.portrait_choices[name][activity] = preset


def cost_figure(core, rows, axis_limit, show_axis):
    """Keep identical horizontal geometry across separate charts."""
    count = len(rows)

    fig, ax = plt.subplots(
        figsize=(10, .56 if count == 1 else 1.30),
        dpi=160,
    )
    fig.subplots_adjust(
        left=.22,
        right=.985,
        top=.98,
        bottom=.10 if count == 1 else .30,
    )

    levels = list(reversed(range(count)))

    for y, (pathway, result, label) in zip(levels, rows):
        positions = core.build_positions(pathway)
        activities = sorted(
            result["costs"],
            key=lambda activity: (
                positions.get(activity, (0, 0))[0],
                activity,
            ),
        )

        left = 0.0

        for activity in activities:
            costs = core.mdt_grouped_costs(
                result["costs"][activity]
            )

            for role, cost in costs.items():
                if cost <= 0:
                    continue

                ax.barh(
                    y,
                    cost,
                    left=left,
                    height=.38,
                    color=COLOURS.get(role, "#888888"),
                    edgecolor="#27334A",
                    linewidth=.3,
                )
                left += cost

            ax.plot(
                [left, left],
                [y-.19, y+.19],
                color="#27334A",
                linewidth=.7,
            )

        ax.text(
            left + axis_limit*.008,
            y,
            f"£{left:,.0f}",
            va="center",
            fontsize=10.5,
            color="#1C2747",
        )

    ax.set_xlim(0, axis_limit)
    ax.set_ylim(-.5, count-.5)
    ax.set_yticks(
        levels,
        [row[2] for row in rows],
    )
    ax.tick_params(
        axis="y",
        labelsize=10.5,
        length=0,
        pad=8,
    )
    ax.tick_params(
        axis="x",
        labelsize=9,
        length=0,
    )
    ax.xaxis.set_major_formatter(
        FuncFormatter(
            lambda value, _: f"£{value:,.0f}"
        )
    )

    if show_axis:
        ax.set_xlabel(
            "Mean staff cost for 100 patients",
            fontsize=9,
        )
    else:
        ax.xaxis.set_visible(False)

    for spine in ax.spines.values():
        spine.set_visible(False)

    return fig


def show_cost_figure(fig):
    buffer = io.BytesIO()
    fig.savefig(
        buffer,
        format="png",
        dpi=160,
        bbox_inches=None,
    )
    st.image(
        buffer.getvalue(),
        width="stretch",
    )
    plt.close(fig)


def add_branding(core):
    seismic, _, _ = core.mdt_image(
        str(ROOT / "assets" / "Logo.png")
    )
    funders, _, _ = core.mdt_image(
        str(ROOT / "assets" / "Funders.png")
    )

    st.markdown(
        f"""
        <div class="kiosk-header">
          <div class="kiosk-header-inner">
            <div class="kiosk-title">
              NHS Lanarkshire<br>
              Breathlessness Pathway Modelling
            </div>
            <img src="data:image/png;base64,{seismic}"
                 alt="SEISMIC SHIFT">
          </div>
        </div>

        <div class="kiosk-footer">
          <img src="data:image/png;base64,{funders}"
               alt="Funded by NIHR and UKRI">
        </div>
        """,
        unsafe_allow_html=True,
    )


def render():
    try:
        core = load_backend()
    except (OSError, SyntaxError, ValueError, KeyError) as error:
        st.error(
            "Keep this file beside "
            "pathwaymodel_NHSL_kiosk_compare.py "
            "and the assets folder."
        )
        st.code(str(error))
        st.stop()

    models = core.get_models()
    alternatives = (
        "Test of change",
        "Potential pathway",
    )

    st.session_state.portrait_activity_names = list(
        core.MDT_ACTIVITIES
    )

    if (
        "portrait_pathway" not in st.session_state
        or "portrait_choices" not in st.session_state
    ):
        reset_demo()

    st.markdown(
        """
        <style>
        :root {
            --kiosk-head:108px;
            --kiosk-foot:66px;
            --kiosk-dock:176px;
        }

        header[data-testid="stHeader"], footer {
            display:none;
        }

        .stMainBlockContainer {
            max-width:1100px;
            padding:
                calc(var(--kiosk-head) + 10px)
                22px
                calc(var(--kiosk-foot) + var(--kiosk-dock) + 16px)
                !important;
        }

        .kiosk-header {
            position:fixed;
            top:0;
            left:0;
            right:0;
            height:var(--kiosk-head);
            z-index:1000;
            background:white;
            border-bottom:1px solid #E5E9EC;
        }

        .kiosk-header-inner {
            max-width:1100px;
            height:100%;
            margin:auto;
            padding:10px 24px;
            box-sizing:border-box;
            display:grid;
            grid-template-columns:1fr auto;
            gap:20px;
            align-items:center;
        }

        .kiosk-title {
            color:#1C2747;
            font-weight:700;
            font-size:clamp(22px, 3vw, 32px);
            line-height:1.12;
        }

        .kiosk-header img {
            width:clamp(140px, 21vw, 230px);
            max-height:82px;
            object-fit:contain;
        }

        .kiosk-footer {
            position:fixed;
            bottom:0;
            left:0;
            right:0;
            height:var(--kiosk-foot);
            z-index:1000;
            background:white;
            border-top:1px solid #E5E9EC;
            display:flex;
            justify-content:center;
            align-items:center;
        }

        .kiosk-footer img {
            height:50px;
            max-width:90vw;
            object-fit:contain;
        }

        [data-testid="stButton"] {
            display:flex;
            justify-content:center;
        }

        [data-testid="stButton"] button {
            width:80% !important;
            min-height:46.4px;
            height:46.4px;
            padding:8px 11px;
        }

        [data-testid="stButton"] button p {
            font-size:1.05rem;
        }

        .st-key-kiosk_comparison {
            position:sticky;
            top:var(--kiosk-head);
            z-index:20;
            background:var(--background-color, white);
            padding:4px 0 8px;
            border-bottom:1px solid #009485;
        }

        .st-key-kiosk_current_image
        [data-testid="stImage"] img {
            max-height:220px;
            object-fit:contain;
        }

        .st-key-kiosk_alternative_image
        [data-testid="stImage"] img {
            max-height:260px;
            object-fit:contain;
        }

        .kiosk-section-label {
            display:block;
            font-size:.92rem;
            font-weight:600;
            color:#1C2747;
            line-height:1.4;
            margin-bottom:6px;
        }

        .kiosk-legend {
            display:flex;
            flex-wrap:wrap;
            justify-content:center;
            gap:9px 24px;
            margin:5px 0 16px;
            font-size:.84rem;
            line-height:1.5;
        }

        .kiosk-chip {
            display:inline-block;
            width:14px;
            height:14px;
            margin-right:6px;
            vertical-align:middle;
            border:1px solid #27334A;
            border-radius:2px;
        }

        .kiosk-result {
            text-align:center;
            font-size:1rem;
            font-weight:600;
            margin-top:10px;
            color:#1C2747;
        }

        .kiosk-adjustment {
            text-align:center;
            font-size:.82rem;
            color:#59636C;
            margin-top:4px;
        }

        .kiosk-mdt-heading {
            font-size:1.35rem;
            font-weight:650;
            margin:8px 0 3px;
            color:#1C2747;
            line-height:1.25;
        }

        .kiosk-instruction {
            font-size:.85rem;
            color:#59636C;
            margin:0 0 3px;
        }

        [class*="st-key-kiosk_activity_"] {
            border:1px solid #DDE3E7;
            border-radius:8px;
            padding:8px 12px !important;
        }

        .activity-title {
            font-size:1rem;
            font-weight:600;
            margin:0 0 3px;
        }

        .activity-description {
            font-size:.88rem;
            line-height:1.3;
            margin:0 0 3px;
        }

        .activity-range {
            font-size:.82rem;
            color:#59636C;
            margin:0;
        }

        .st-key-kiosk_bottom {
            position:fixed;
            bottom:var(--kiosk-foot);
            left:50%;
            transform:translateX(-50%);
            width:min(calc(100% - 44px), 1056px);
            max-height:46vh;
            overflow-y:auto;
            padding:8px 0;
            z-index:80;
            background:var(--background-color, white);
            box-shadow:0 -5px 14px rgba(0,0,0,.06);
        }

        @media(max-height:1350px) {
            .st-key-kiosk_comparison {
                position:static;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    add_branding(core)

    with st.spinner("Preparing the comparison…"):
        baseline = {
            name: core.mdt_baseline(model)
            for name, model in models.items()
        }

    current = baseline["Current pathway"]

    largest = {
        name: core.mdt_scenario(
            baseline[name],
            {
                activity: "Longer"
                for activity in core.MDT_ACTIVITIES
            },
        )
        for name in alternatives
    }

    axis_limit = max(
        [core.mdt_total(current)]
        + [
            core.mdt_total(result)
            for result in largest.values()
        ]
    ) * 1.18

    selected = st.session_state.portrait_pathway
    choices = st.session_state.portrait_choices[selected]
    original = baseline[selected]
    changed = core.mdt_scenario(original, choices)

    reference_cost = core.mdt_total(current)
    difference = core.mdt_total(changed) - reference_cost

    percent = (
        difference/reference_cost*100
        if reference_cost else 0
    )
    adjustment = (
        core.mdt_total(changed)
        - core.mdt_total(original)
    )

    with st.container(
        key="kiosk_main",
        gap="xsmall",
    ):
        with st.container(
            key="kiosk_comparison",
            gap="xsmall",
        ):
            st.markdown(
                '<div class="kiosk-section-label">'
                'Current pathway — fixed reference&nbsp;</div>',
                unsafe_allow_html=True,
            )

            with st.container(key="kiosk_current_image"):
                st.image(
                    core.mdt_diagram(
                        "Current pathway",
                        current,
                        current,
                    ),
                    width="stretch",
                )

            show_cost_figure(
                cost_figure(
                    core,
                    [
                        (
                            "Current pathway",
                            current,
                            "Current reference",
                        )
                    ],
                    axis_limit,
                    False,
                )
            )

            for column, name in zip(
                st.columns(2), alternatives
            ):
                with column:
                    st.button(
                        name,
                        key=f"portrait_path_{name}",
                        width="stretch",
                        type=(
                            "primary"
                            if name == selected
                            else "secondary"
                        ),
                        on_click=choose_pathway,
                        args=(name,),
                    )

            st.markdown(
                '<div class="kiosk-section-label">'
                f'{html.escape(selected)} — your settings&nbsp;'
                '</div>',
                unsafe_allow_html=True,
            )

            with st.container(
                key="kiosk_alternative_image"
            ):
                st.image(
                    core.mdt_diagram(
                        selected,
                        changed,
                        largest[selected],
                    ),
                    width="stretch",
                )

            show_cost_figure(
                cost_figure(
                    core,
                    [
                        (
                            selected,
                            original,
                            "Original settings",
                        ),
                        (
                            selected,
                            changed,
                            "Your settings",
                        ),
                    ],
                    axis_limit,
                    True,
                )
            )

            roles = sorted({
                core.mdt_group(role)
                for name in ("Current pathway", selected)
                for role in core.mdt_roles(models[name])
            })

            legend = (
                '<div class="kiosk-legend">'
                + "".join(
                    '<span><i class="kiosk-chip" '
                    'style="background:'
                    + COLOURS.get(role, "#888888")
                    + '"></i>'
                    + html.escape(role)
                    + "</span>"
                    for role in roles
                )
                + "</div>"
            )

            st.markdown(
                legend
                + '<div class="kiosk-result">'
                'Compared with Current pathway: '
                f'£{difference:+,.2f} ({percent:+.1f}%)'
                '</div>'
                + '<div class="kiosk-adjustment">'
                f'Your MDT changes: £{adjustment:+,.2f} '
                f'against {html.escape(selected)}'
                "'s original settings.</div>",
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="kiosk-mdt-heading">Explore the MDT (multidisciplinary team) activities</div><div class="kiosk-mdt-explanation">An MDT brings professionals from different specialties together to review a patient\'s care. Here, respiratory and cardiology consultants work with a nurse coordinator.</div><div class="kiosk-instruction">Choose Shorter (−25%), Original or Longer (+25%). The diagrams and bars update immediately.</div>',
            unsafe_allow_html=True,
        )

        for index, (activity, label) in enumerate(
            core.MDT_ACTIVITIES.items()
        ):
            bounds = models[selected]["durations"][activity]
            preset = choices[activity]
            factor = core.MDT_PRESETS[preset]

            with st.container(
                key=f"kiosk_activity_{index}",
                gap="xsmall",
            ):
                explanation, controls = st.columns(
                    [2.3, 2.7],
                    vertical_alignment="center",
                )

                with explanation:
                    st.markdown(
                        '<div class="activity-title">'
                        f'{html.escape(label)}</div>'
                        '<div class="activity-description">'
                        f'{html.escape(DESCRIPTIONS[activity])}'
                        '</div>'
                        '<div class="activity-range">'
                        f'{bounds[0]*factor:g}–'
                        f'{bounds[1]*factor:g} min per patient'
                        '</div>',
                        unsafe_allow_html=True,
                    )

                with controls:
                    for column, option in zip(
                        st.columns(3), core.MDT_PRESETS
                    ):
                        with column:
                            st.button(
                                option,
                                key=(
                                    f"portrait_time_{selected}_"
                                    f"{activity}_{option}"
                                ),
                                width="stretch",
                                type=(
                                    "primary"
                                    if option == preset
                                    else "secondary"
                                ),
                                on_click=choose_time,
                                args=(activity, option),
                            )

    # Fixed bottom controls, above the funder logos.
    with st.container(
        key="kiosk_bottom",
        gap="xsmall",
    ):
        st.button('Start again', key='portrait_reset', width='stretch', on_click=reset_demo, type='primary')

        with st.expander(
            "View model settings — inactive controls"
        ):
            st.slider(
                "Patients",
                1, 500, core.MDT_PATIENTS,
                disabled=True,
                key="portrait_fixed_patients",
            )

            current_tab, alternative_tab = st.tabs([
                "Current pathway — fixed",
                selected,
            ])

            for tab, name in (
                (current_tab, "Current pathway"),
                (alternative_tab, selected),
            ):
                with tab:
                    st.markdown("**Staff costing bands**")

                    for role in core.mdt_roles(models[name]):
                        st.selectbox(
                            role,
                            list(core.MDT_RATES),
                            index=list(core.MDT_RATES).index(
                                core.mdt_band(role)
                            ),
                            disabled=True,
                            key=f"portrait_band_{name}_{role}",
                        )

                    st.markdown("**Activity time ranges**")

                    for activity, bounds in models[name]["durations"].items():
                        preset = (
                            choices.get(activity, "Original")
                            if name == selected
                            else "Original"
                        )
                        factor = core.MDT_PRESETS[preset]

                        st.markdown(f"**{activity}**")
                        low, high = st.columns(2)

                        for column, label, value in (
                            (
                                low,
                                "Minimum (minutes)",
                                bounds[0]*factor,
                            ),
                            (
                                high,
                                "Maximum (minutes)",
                                bounds[1]*factor,
                            ),
                        ):
                            with column:
                                st.number_input(
                                    label,
                                    value=float(value),
                                    disabled=True,
                                    key=(
                                        f"portrait_{name}_{activity}_"
                                        f"{preset}_{label}"
                                    ),
                                )

        with st.expander("How to read the comparison"):
            st.write(
                "The Current pathway stays fixed. Its cost "
                "bar is directly under its diagram. The "
                "selected alternative has two bars: original "
                "settings and your settings. Every bar uses "
                "the same £ scale, and staff colours match "
                "the diagram overlays."
            )
            st.write(
                "Each baseline averages ten simulations of "
                "100 patients. Changes reuse those journeys "
                "and scale only the chosen MDT activity times "
                "and associated costs."
            )
            st.write(
                "The MDT review is a joint meeting. "
                "A 15-minute review uses 15 minutes from "
                "each of the three professionals, giving "
                "45 staff-minutes. Onboarding and follow-up "
                "are nurse coordinator activities."
            )
            st.write(
                "Times are per patient, as assumed in the "
                "original model. Waiting times, meeting "
                "schedules, staff availability, care quality "
                "and patient outcomes are not modelled."
            )


render()

# PORTRAIT_LAYOUT_FIXES
st.markdown('\n<style>\n:root {--kiosk-dock:152px;}\n\n.stMainBlockContainer {\n    padding-bottom:calc(\n        var(--kiosk-foot) + var(--kiosk-dock) + 10px\n    ) !important;\n}\n\n.stMainBlockContainer > [data-testid="stVerticalBlock"] {\n    gap:0 !important;\n}\n\n.st-key-kiosk_main {\n    min-height:calc(\n        100dvh - var(--kiosk-head) - var(--kiosk-foot)\n        - var(--kiosk-dock) - 20px\n    ) !important;\n    height:auto !important;\n    justify-content:space-between !important;\n    gap:10px !important;\n}\n\n.st-key-kiosk_main > div {\n    flex-shrink:0 !important;\n}\n\n.st-key-kiosk_comparison {\n    position:static !important;\n    height:auto !important;\n    min-height:0 !important;\n    flex-shrink:0 !important;\n    box-sizing:border-box;\n    padding-bottom:14px !important;\n}\n\n.kiosk-result {\n    margin-top:16px !important;\n    line-height:1.4 !important;\n}\n\n.kiosk-adjustment {\n    margin-top:6px !important;\n    margin-bottom:0 !important;\n    padding-bottom:12px !important;\n    line-height:1.45 !important;\n}\n\n.kiosk-legend {\n    margin-bottom:18px !important;\n}\n\n.kiosk-mdt-heading {\n    margin-top:0 !important;\n}\n\n.kiosk-mdt-explanation {\n    margin:6px 0 8px;\n    font-size:.92rem;\n    line-height:1.4;\n    color:#34414D;\n}\n\n.kiosk-instruction {\n    margin-bottom:8px !important;\n}\n\n[class*="st-key-kiosk_activity_"] {\n    min-height:108px !important;\n    height:auto !important;\n    flex:0 0 auto !important;\n    padding:12px 14px !important;\n    box-sizing:border-box;\n    overflow:visible;\n}\n\n.activity-description {\n    line-height:1.4 !important;\n    margin-bottom:5px !important;\n}\n\n.activity-range {\n    margin-top:4px !important;\n    line-height:1.35 !important;\n    padding-bottom:2px;\n}\n\n.st-key-kiosk_bottom [data-testid="stButton"] button {\n    background:#177F6D !important;\n    border-color:#177F6D !important;\n    color:white !important;\n    font-weight:600;\n}\n\n.st-key-kiosk_bottom [data-testid="stButton"] button:hover {\n    background:#126857 !important;\n    border-color:#126857 !important;\n}\n\n@media(max-height:1350px) {\n    .st-key-kiosk_main {\n        min-height:0 !important;\n        justify-content:flex-start !important;\n    }\n}\n</style>\n', unsafe_allow_html=True)
