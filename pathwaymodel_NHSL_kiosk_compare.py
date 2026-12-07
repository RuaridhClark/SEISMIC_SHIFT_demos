# Run with Streamlit using the following command:
# streamlit run "C:\Users\pxb08145\OneDrive - University of Strathclyde\Documents\GitHub\SEISMIC_SHIFT_demos\SEISMIC_SHIFT_demos\pathwaymodel_NHSL_kiosk.py"

import streamlit as st
import simpy
import random
import pandas as pd
import networkx as nx
import copy
import matplotlib.pyplot as plt
from collections import defaultdict
from pathlib import Path
from PIL import Image

st.set_page_config(layout="wide")

if "reset_version" not in st.session_state:
    st.session_state.reset_version = 0

# ---------- HEADER ----------
col1, col2 = st.columns([4, 2])

with col1:
    st.markdown(
        "<h1 style='color:#1C2747; font-family:\"Yu Gothic UI\", sans-serif;'>"
        "NHSL Breathlessness <br> Pathway Modelling</h1>",
        unsafe_allow_html=True
    )

with col2:
    base_dir = Path(__file__).parent
    img = Image.open(base_dir / "assets" / "Logo.png")
    st.image(img, width=250)

# =========================================================
# Healthcare Pathway Models
# =========================================================

def get_models():

    return {
        "Current pathway": {
            "edges": {
                "Start": [("GP appointment", 1.0)],
                "GP appointment": [("Respiratory referral admin", 0.558),("Cardiology referral admin", 0.442)],
                "Respiratory referral admin": [("Respiratory Referral vetting", 1.0)],
                "Cardiology referral admin": [("Cardiology Referral vetting", 1.0)],
                "Respiratory Referral vetting": [("Respiratory clinic", 1.0)],
                "Cardiology Referral vetting": [("Cardiology clinic", 1.0)],
                "Respiratory clinic": [("Respiratory test admin", 1.0)],
                "Cardiology clinic": [("Cardiology test admin", 1.0)],
                "Respiratory test admin": [("Respiratory tests", 1.0)],
                "Cardiology test admin": [("Cardiology tests", 1.0)],
                "Respiratory tests": [("Respiratory Review", 1.0)],
                "Cardiology tests": [("Cardiology Review", 0.565),("Respiratory referral admin", 0.435)],
                "Respiratory Review": [("Respiratory review admin", 1.0)],
                "Cardiology Review": [("Cardiology review admin", 1.0)],
                "Respiratory review admin": [("End", 0.87),("GP appointment", 0.13)],
                "Cardiology review admin": [("End", 0.931),("GP appointment", 0.069)],
            },
            "durations": {
                "GP appointment": (10, 20),
                "Respiratory referral admin": (5, 15),
                "Cardiology referral admin": (5, 15),
                "Respiratory Referral vetting": (2, 4),
                "Cardiology Referral vetting": (2, 4),
                "Respiratory clinic": (25, 35),
                "Cardiology clinic": (25, 35),
                "Respiratory test admin": (5, 15),
                "Cardiology test admin": (5, 15),
                "Respiratory tests": (15, 25),
                "Cardiology tests": (15, 25),
                "Respiratory Review": (20, 30),
                "Cardiology Review": (20, 30),
                "Respiratory review admin": (6, 10),
                "Cardiology review admin": (6, 10),
            },
            "staff_roles": {
                "GP appointment": "GP",

                "Respiratory referral admin": "Admin",
                "Cardiology referral admin": "Admin",

                "Respiratory Referral vetting": "Respiratory Consultant",
                "Cardiology Referral vetting": "Cardiology Consultant",

                "Respiratory clinic": {
                    "Respiratory Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },
                "Cardiology clinic": {
                    "Cardiology Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },

                "Respiratory test admin": "Respiratory Consultant",
                "Cardiology test admin": "Cardiology Consultant",

                "Respiratory tests": "Technician",
                "Cardiology tests": "Technician",

                "Respiratory Review": {
                    "Respiratory Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },
                "Cardiology Review": {
                    "Cardiology Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },

                "Respiratory review admin": "Respiratory Consultant",
                "Cardiology review admin": "Cardiology Consultant",
            },
        },

        "Test of change": {
            "edges": {
                "Start": [("GP appointment", 1.0)],
                "GP appointment": [("Respiratory referral admin", 0.558),("Cardiology referral admin", 0.442)],
                "Respiratory referral admin": [("Respiratory Referral vetting", 1.0)],
                "Cardiology referral admin": [("Cardiology Referral vetting", 1.0)],
                "Respiratory Referral vetting": [("Patient identification", 1.0)],
                "Cardiology Referral vetting": [("Patient identification", 1.0)],
                "Patient identification": [("Breathlessness MDT onboarding", 1.0)],
                "Breathlessness MDT onboarding": [("MDT review", 1.0)],
                "MDT review": [("Test admin", 1.0)],
                "Test admin": [("Diagnostic tests", 1.0)],
                "Diagnostic tests": [("Test review", 1.0)],
                "Test review": [("Patient follow-up", 1.0)],
                "Patient follow-up": [("Respiratory Review", 12/42),("Cardiology Review", 8/42),("Pulmonary rehab", 1/42),("Respiratory physiotherapy", 4/42),("GP nurse appointment", 6/42),("End", 11/42)],
                "Respiratory Review": [("Respiratory review admin", 1.0)],
                "Cardiology Review": [("Cardiology review admin", 1.0)],
                "Respiratory review admin": [("End", 1.0)],
                "Cardiology review admin": [("End", 1.0)],
                "Pulmonary rehab": [("End", 1.0)],
                "Respiratory physiotherapy": [("End", 1.0)],
                "GP nurse appointment": [("End", 1.0)],
            },
            "durations": {
                "GP appointment": (10, 20),
                "Respiratory referral admin": (5, 15),
                "Cardiology referral admin": (5, 15),
                "Respiratory Referral vetting": (2, 4),
                "Cardiology Referral vetting": (2, 4),
                "Patient identification": (213, 321),
                "Breathlessness MDT onboarding": (18, 28),
                "MDT review": (13, 17),
                "Test admin": (4, 8),
                "Diagnostic tests": (15, 25),
                "Test review": (3, 7),
                "Patient follow-up": (14, 18),
                "Respiratory Review": (20, 30),
                "Cardiology Review": (20, 30),
                "Respiratory review admin": (6, 10),
                "Cardiology review admin": (6, 10),
                "Pulmonary rehab": (10, 20),
                "Respiratory physiotherapy": (10, 20),
                "GP nurse appointment": (10, 20),
            },
            "staff_roles": {
                "GP appointment": "GP",

                "Respiratory referral admin": "Admin",
                "Cardiology referral admin": "Admin",

                "Respiratory Referral vetting": "Respiratory Consultant",
                "Cardiology Referral vetting": "Cardiology Consultant",

                "Patient identification": "Nurse coordinator",
                "Breathlessness MDT onboarding": "Nurse coordinator",

                "MDT review": {
                    "Respiratory Consultant": 1,
                    "Cardiology Consultant": 1,
                    "Nurse coordinator": 1,
                },

                "Test admin": "Nurse coordinator",
                "Diagnostic tests": "Technician",
                "Test review": {
                    "Respiratory Consultant": 17/(17+8),
                    "Cardiology Consultant": 8/(17+8)
                },

                "Patient follow-up": "Nurse coordinator",

                "Respiratory Review": {
                    "Respiratory Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },
                "Cardiology Review": {
                    "Cardiology Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },

                "Respiratory review admin": "Respiratory Consultant",
                "Cardiology review admin": "Cardiology Consultant",

                "Pulmonary rehab": "Rehab nurse",
                "Respiratory physiotherapy": "Respiratory Physio",
                "GP nurse appointment": "GP nurse",
            },
        },

        "Potential pathway": {
            "edges": {
                "Start": [("GP appointment", 1.0)],
                "GP appointment": [("GP patient identification", 1.0)],
                "GP patient identification": [("Pathway referral vetting", 1.0)],
                "Pathway referral vetting": [("Breathlessness MDT onboarding", 1.0)],
                "Breathlessness MDT onboarding": [("MDT review", 1.0)],
                "MDT review": [("Test admin", 1.0)],
                "Test admin": [("Diagnostic tests", 1.0)],
                "Diagnostic tests": [("Test review", 1.0)],
                "Test review": [("Patient follow-up", 1.0)],
                "Patient follow-up": [("Respiratory referral admin", 12/42),("Cardiology referral admin", 8/42),("Pulmonary rehab", 1/42),("Respiratory physiotherapy", 4/42),("GP nurse appointment", 6/42),("End", 11/42)],
                "Respiratory referral admin": [("Respiratory Review", 1.0)],
                "Cardiology referral admin": [("Cardiology Review", 1.0)],
                "Respiratory Review": [("Respiratory review admin", 1.0)],
                "Cardiology Review": [("Cardiology review admin", 1.0)],
                "Respiratory review admin": [("End", 1.0)],
                "Cardiology review admin": [("End", 1.0)],
                "Pulmonary rehab": [("End", 1.0)],
                "Respiratory physiotherapy": [("End", 1.0)],
                "GP nurse appointment": [("End", 1.0)],
            },
            "durations": {
                "GP appointment": (10, 20),
                "GP patient identification": (5, 15),
                "Pathway referral vetting": (2, 4),
                "Breathlessness MDT onboarding": (18, 28),
                "MDT review": (13, 17),
                "Test admin": (4, 8),
                "Diagnostic tests": (15, 25),
                "Test review": (3, 7),
                "Patient follow-up": (14, 18),
                "Respiratory referral admin": (5, 15),
                "Cardiology referral admin": (5, 15),
                "Respiratory Review": (20, 30),
                "Cardiology Review": (20, 30),
                "Respiratory review admin": (6, 10),
                "Cardiology review admin": (6, 10),
                "Pulmonary rehab": (10, 20),
                "Respiratory physiotherapy": (10, 20),
                "GP nurse appointment": (10, 20),
            },
            "staff_roles": {
                "GP appointment": "GP",

                "GP patient identification": "GP nurse",
                "Pathway referral vetting": "Nurse coordinator",

                "Breathlessness MDT onboarding": "Nurse coordinator",

                "MDT review": {
                    "Respiratory Consultant": 1,
                    "Cardiology Consultant": 1,
                    "Nurse coordinator": 1,
                },

                "Test admin": "Nurse coordinator",
                "Diagnostic tests": "Technician",
                "Test review": {
                    "Respiratory Consultant": 17/(17+8),
                    "Cardiology Consultant": 8/(17+8)
                },

                "Patient follow-up": "Nurse coordinator",

                "Respiratory referral admin": "Admin",
                "Cardiology referral admin": "Admin",

                "Respiratory Review": {
                    "Respiratory Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },
                "Cardiology Review": {
                    "Cardiology Consultant": 1.0,
                    "Speciality Nurse": 1.0  
                },

                "Respiratory review admin": "Respiratory Consultant",
                "Cardiology review admin": "Cardiology Consultant",

                "Pulmonary rehab": "Rehab nurse",
                "Respiratory physiotherapy": "Respiratory Physio",
                "GP nurse appointment": "GP nurse",
            },
        },
    }



# =========================================================
# Healthcare Pathway Models
# =========================================================


def build_positions_nx(pathway_name):

    if pathway_name == "Current pathway":
        return {
            "Start": (-8, 0),
            "GP appointment": (0, 0),

            "Respiratory referral admin": (4, .025), "Respiratory Referral vetting": (4, .05),
            "Cardiology referral admin": (4, -.025), "Cardiology Referral vetting": (4, -.05),

            "Respiratory clinic": (8, .0325),
            "Cardiology clinic": (8, -.0325),

            "Respiratory test admin": (12, .05), "Respiratory tests": (12, .025),
            "Cardiology test admin": (12, -.05), "Cardiology tests": (12, -.025),

            "Respiratory Review": (20, .05), "Respiratory review admin": (20, .025),
            "Cardiology Review": (20, -.05), "Cardiology review admin": (20, -.025),

            "End": (26, 0),
        }

    elif pathway_name == "Test of change":
        # No GP loop-back → cleaner straight flow
        return {
            "Start": (-8, 0),
            "GP appointment": (0, 0),            
            "Respiratory referral admin": (0, 1.5),
            "Cardiology referral admin": (0, -1.5),
            "Respiratory Referral vetting": (6, 1),
            "Cardiology Referral vetting": (6, -1),
            "Patient identification": (6, 0),
            "Breathlessness MDT onboarding": (10, .75),
            "MDT review": (12, 0),
            "Test admin": (17, .75),
            "Diagnostic tests": (17, 0),
            "Test review": (17, -.75),
            "Patient follow-up": (21, 0),
            "Respiratory Review": (26, 1.5),
            "Cardiology Review": (26, -1.5),
            "Respiratory review admin": (30, 1),
            "Cardiology review admin": (30, -1),
            "Pulmonary rehab": (27, -.25),
            "Respiratory physiotherapy": (27, -.75),
            "GP nurse appointment": (27, .5),
            "End": (35, 0),
        }

    elif pathway_name == "Potential pathway":
        # Example: compress branches closer together
        return {
            "Start": (-8, 0),
            "GP appointment": (0, 0),   
            "GP patient identification": (3, .75),
            "Pathway referral vetting": (6, 0),
            "Breathlessness MDT onboarding": (10, .75),
            "MDT review": (12, 0),
            "Test admin": (17, .75),
            "Diagnostic tests": (17, 0),
            "Test review": (17, -.75),
            "Patient follow-up": (21, 0),
            "Respiratory referral admin": (23, 1),
            "Cardiology referral admin": (23, -1),
            "Respiratory Review": (26, 1.5),
            "Cardiology Review": (26, -1.5),
            "Respiratory review admin": (30, 1),
            "Cardiology review admin": (30, -1),
            "Pulmonary rehab": (27, -.25),
            "Respiratory physiotherapy": (27, -.75),
            "GP nurse appointment": (27, .5),
            "End": (35, 0),
        }
    
def build_positions(pathway_name):
    if pathway_name == "Current pathway":
        return {
            "Start": (120, 250),
            "GP appointment": (725, 450),
            "Respiratory referral admin": (1350, 550),
            "Cardiology referral admin": (1350, 600),
            "Respiratory Referral vetting": (1450, 550),
            "Cardiology Referral vetting": (1450, 600),
            "Respiratory clinic": (1850, 225),
            "Cardiology clinic": (1850, 925),
            "Respiratory test admin": (2590, 225),
            "Cardiology test admin": (2590, 925),
            "Respiratory tests": (2710, 225),
            "Cardiology tests": (2710, 925),
            "Respiratory Review": (3370, 225),
            "Cardiology Review": (3370, 925),
            "Respiratory review admin": (3500, 225),
            "Cardiology review admin": (3500, 925),
            "End": (3700, 250),
        }

    elif pathway_name == "Test of change":
        # No GP loop-back → cleaner straight flow
        return {
            "Start": (120, 250),
            "GP appointment": (825, 625),            
            "Respiratory referral admin": (1150, 625),
            "Cardiology referral admin": (1150, 600),
            "Respiratory Referral vetting": (1250, 625),
            "Cardiology Referral vetting": (1250, 600),
            "Patient identification": (1550, 625),
            "Breathlessness MDT onboarding": (2280, 625),
            "MDT review": (3025, 430),
            "Test admin": (2900, 790),
            "Diagnostic tests": (3025, 1120),
            "Test review": (3025, 790),
            "Patient follow-up": (3150, 790),
            "Respiratory Review": (3850, 225),
            "Cardiology Review": (3850, 535),
            "Respiratory review admin": (3950, 225),
            "Cardiology review admin": (3950, 535),
            "Pulmonary rehab": (3850, 780),
            "Respiratory physiotherapy": (3950, 780),
            "GP nurse appointment": (3900, 1030),
            "End": (3700, 250),
        }

    elif pathway_name == "Potential pathway":
        # Example: compress branches closer together
        return {
            "Start": (120, 250),
            "GP appointment": (750, 625),
            "GP patient identification": (875, 625),
            "Breathlessness MDT onboarding": (1570, 625),
            "MDT review": (2300, 430),
            "Test admin": (2262.5, 790),
            "Diagnostic tests": (2300, 1120),
            "Test review": (2150, 790),
            "Patient follow-up": (2370, 790),
            "Respiratory referral admin": (3070, 225),
            "Cardiology referral admin": (3070, 535),
            "Pathway referral vetting": (2475, 790),
            "Respiratory Review": (3170, 225),
            "Cardiology Review": (3170, 535),
            "Respiratory review admin": (3270, 225),
            "Cardiology review admin": (3270, 535),
            "Pulmonary rehab": (3170, 780),
            "Respiratory physiotherapy": (3170, 780),
            "GP nurse appointment": (3170, 1030),
            "End": (3700, 250),
        }
    

# =========================================================
# Simulation Engine
# =========================================================

# =========================================================
# MDT kiosk: original pathways, linked overlays and cost bars
# =========================================================

import base64
import html
import io
from matplotlib.ticker import FuncFormatter

MDT_ACTIVITIES = {
    "Breathlessness MDT onboarding": "MDT onboarding",
    "MDT review": "MDT review",
    "Patient follow-up": "Patient follow-up",
}
MDT_PRESETS = {"Shorter": 0.75, "Original": 1.0, "Longer": 1.25}
MDT_PATIENTS, MDT_RUNS = 100, 10

MDT_IMAGES = {
    "Current pathway": "Current_pathway_model.png",
    "Test of change": "ToC_pathway_model.png",
    "Potential pathway": "Proposed_pathway_model.png",
}

MDT_RATES = {
    "Band 2": .39, "Band 3": .43, "Band 4": .47,
    "Band 5": .59, "Band 6": .72, "Band 7": .85,
    "Band 8A": .96, "Band 8B": 1.13, "Band 8C": 1.34,
    "Band 8D": 1.55, "Band 9": 1.83,
}

MDT_BANDS = {
    "GP": "Band 8B",
    "Admin": "Band 3",
    "Technician": "Band 4",
    "Speciality Nurse": "Band 6",
    "Nurse coordinator": "Band 7",
    "Cardiology Consultant": "Band 8B",
    "Respiratory Consultant": "Band 8B",
    "Rehab nurse": "Band 7",
    "Respiratory Physio": "Band 7",
    "GP nurse": "Band 6",
}

MDT_COLOURS = {
    "Admin": "#E3D200",
    "Speciality Consultant": "#F9A664",
    "GP": "#E6829E",
    "Speciality Nurse": "#00D2A8",
    "Nurse coordinator": "#067A63",
    "GP nurse": "#1D7A06",
    "Technician": "#20A5CD",
    "Rehab nurse": "#00BFA6",
    "Respiratory Physio": "#00BFA6",
}


def mdt_band(role):
    return next(
        (band for name, band in MDT_BANDS.items()
         if name.casefold() == role.casefold()),
        "Band 6",
    )


def mdt_roles(model):
    roles = set()
    for mix in model["staff_roles"].values():
        roles.update([mix] if isinstance(mix, str) else mix)
    return sorted(roles)


def mdt_group(role):
    if role in ("Respiratory Consultant", "Cardiology Consultant"):
        return "Speciality Consultant"
    return role


def mdt_grouped_costs(costs):
    grouped = defaultdict(float)
    for role, value in costs.items():
        grouped[mdt_group(role)] += value
    return dict(sorted(grouped.items()))


@st.cache_data(show_spinner=False)
def mdt_baseline(model):
    costs = {
        activity: defaultdict(float)
        for activity in model["durations"]
    }
    minutes = defaultdict(float)
    rates = {
        role: MDT_RATES[mdt_band(role)]
        for role in mdt_roles(model)
    }

    for repetition in range(MDT_RUNS):
        env = simpy.Environment()

        def patient(number):
            rng = random.Random(100000 * (repetition + 1) + number)
            node = "Start"

            for _ in range(1000):
                destinations, weights = zip(*model["edges"][node])
                node = rng.choices(destinations, weights=weights)[0]

                if node == "End":
                    return

                duration = rng.uniform(*model["durations"][node])
                yield env.timeout(duration)

                mix = model["staff_roles"].get(node, {})
                if isinstance(mix, str):
                    mix = {mix: 1.0}

                for role, weight in mix.items():
                    staff_time = duration * weight
                    costs[node][role] += staff_time * rates[role]
                    minutes[node] += staff_time

            raise RuntimeError("A patient exceeded 1,000 activities.")

        def arrivals():
            for number in range(MDT_PATIENTS):
                env.process(patient(number))
                yield env.timeout(1)

        env.process(arrivals())
        env.run()

    return {
        "costs": {
            activity: {
                role: cost / MDT_RUNS
                for role, cost in activity_costs.items()
            }
            for activity, activity_costs in costs.items()
        },
        "minutes": {
            activity: value / MDT_RUNS
            for activity, value in minutes.items()
        },
    }


def mdt_scenario(baseline, presets):
    result = copy.deepcopy(baseline)

    for activity, choice in presets.items():
        factor = MDT_PRESETS[choice]

        if activity in result["costs"]:
            result["costs"][activity] = {
                role: cost * factor
                for role, cost in result["costs"][activity].items()
            }

        if activity in result["minutes"]:
            result["minutes"][activity] *= factor

    return result


def mdt_total(result):
    return sum(
        sum(costs.values())
        for costs in result["costs"].values()
    )


def mdt_select_pathway(name):
    st.session_state.mdt_pathway = name


def mdt_select_preset(activity, preset):
    name = st.session_state.mdt_pathway
    st.session_state.mdt_choices[name][activity] = preset


def mdt_reset():
    st.session_state.mdt_pathway = "Test of change"
    st.session_state.mdt_choices = {
        name: {
            activity: "Original"
            for activity in MDT_ACTIVITIES
        }
        for name in get_models()
    }


@st.cache_data(show_spinner=False)
def mdt_image(path):
    data = Path(path).read_bytes()

    with Image.open(io.BytesIO(data)) as picture:
        width, height = picture.size

    return base64.b64encode(data).decode("ascii"), width, height


def mdt_overlay_sign(name, activity):
    if name == "Current pathway":
        upper = {
            "GP appointment",
            "Respiratory referral admin",
            "Respiratory Referral vetting",
            "Respiratory review admin",
            "Respiratory Review",
            "Respiratory clinic",
            "Respiratory test admin",
            "Respiratory tests",
        }
        return -1 if activity in upper else 1

    return 1 if activity == "Diagnostic tests" else -1


def mdt_diagram(name, result, largest_result):
    image_path = (
        Path(__file__).parent / "assets" / MDT_IMAGES[name]
    )
    image_data, width, height = mdt_image(str(image_path))
    positions = build_positions(name)

    scale, bar_width = .045, 75
    y_min, y_max = 0.0, float(height)

    # Fixed framing prevents the diagram resizing between presets.
    for activity, costs in largest_result["costs"].items():
        if activity not in positions:
            continue

        endpoint = (
            positions[activity][1]
            + mdt_overlay_sign(name, activity)
            * sum(costs.values()) * scale
        )
        y_min = min(y_min, endpoint - 12)
        y_max = max(y_max, endpoint + 12)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 {y_min:g} {width} {y_max-y_min:g}" '
        f'role="img" aria-label="{html.escape(name)} '
        f'with staff cost overlays">',

        f'<rect x="0" y="{y_min:g}" width="{width}" '
        f'height="{y_max-y_min:g}" fill="white"/>',

        f'<image href="data:image/png;base64,{image_data}" '
        f'x="0" y="0" width="{width}" height="{height}"/>',
    ]

    for activity, costs in result["costs"].items():
        if activity not in positions:
            continue

        x, bottom = positions[activity]
        sign = mdt_overlay_sign(name, activity)

        for role, cost in mdt_grouped_costs(costs).items():
            signed_height = cost * scale * sign

            if signed_height == 0:
                continue

            top = min(bottom, bottom + signed_height)
            colour = MDT_COLOURS.get(role, "#888888")
            title = html.escape(
                f"{activity}: {role}, £{cost:,.2f}"
            )

            parts.append(
                f'<rect x="{x-bar_width/2:g}" y="{top:g}" '
                f'width="{bar_width}" '
                f'height="{abs(signed_height):g}" '
                f'fill="{colour}" stroke="#1C2747" '
                f'stroke-width="4.5">'
                f'<title>{title}</title></rect>'
            )
            bottom += signed_height

    return "".join(parts) + "</svg>"


def mdt_cost_chart(name, baseline, scenario, axis_limit):
    positions = build_positions(name)
    activities = sorted(
        baseline["costs"],
        key=lambda activity: (
            positions.get(activity, (0, 0))[0],
            activity,
        ),
    )

    fig, ax = plt.subplots(figsize=(18, 1.9), dpi=130)
    fig.subplots_adjust(
        left=.10, right=.99, top=.94, bottom=.29
    )

    for y, result in [(1, baseline), (0, scenario)]:
        left = 0.0

        for activity in activities:
            costs = mdt_grouped_costs(
                result["costs"].get(activity, {})
            )

            for role, cost in costs.items():
                if cost <= 0:
                    continue

                ax.barh(
                    y, cost, left=left, height=.36,
                    color=MDT_COLOURS.get(role, "#888888"),
                    edgecolor="#1C2747",
                    linewidth=.5,
                )
                left += cost

            # Dividers separate activities within each row.
            ax.plot(
                [left, left], [y-.18, y+.18],
                color="#1C2747", linewidth=.9,
            )

        ax.text(
            left + axis_limit * .008, y,
            f"£{left:,.0f}",
            va="center", fontsize=10, color="#1C2747",
        )

    # Shared across both rows, every pathway and every preset.
    ax.set_xlim(0, axis_limit)
    ax.set_ylim(-.5, 1.5)
    ax.set_yticks([1, 0], ["Original", "Your changes"])
    ax.xaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"£{x:,.0f}")
    )
    ax.tick_params(axis="both", labelsize=9, length=0)
    ax.set_xlabel(
        "Mean staff cost for 100 patients", fontsize=9
    )

    for spine in ax.spines.values():
        spine.set_visible(False)

    return fig


def reference_reset():
    st.session_state.reference_pathway = "Test of change"
    st.session_state.reference_choices = {
        name: {
            activity: "Original"
            for activity in MDT_ACTIVITIES
        }
        for name in ("Test of change", "Potential pathway")
    }


def reference_select_pathway(name):
    st.session_state.reference_pathway = name


def reference_select_preset(activity, preset):
    name = st.session_state.reference_pathway
    st.session_state.reference_choices[name][activity] = preset


def reference_cost_chart(
    selected_name,
    current,
    alternative_original,
    alternative_changed,
    axis_limit,
):
    rows = [
        (
            "Current pathway",
            current,
            "Current pathway\nfixed reference",
        ),
        (
            selected_name,
            alternative_original,
            f"{selected_name}\noriginal settings",
        ),
        (
            selected_name,
            alternative_changed,
            f"{selected_name}\nyour settings",
        ),
    ]

    fig, ax = plt.subplots(figsize=(9.8, 2.65), dpi=160)
    fig.subplots_adjust(
        left=.26, right=.99, top=.97, bottom=.24
    )

    for y, (name, result, label) in zip([2, 1, 0], rows):
        positions = build_positions(name)
        activities = sorted(
            result["costs"],
            key=lambda activity: (
                positions.get(activity, (0, 0))[0],
                activity,
            ),
        )

        left = 0.0

        for activity in activities:
            costs = mdt_grouped_costs(
                result["costs"][activity]
            )

            for role, cost in costs.items():
                if cost <= 0:
                    continue

                ax.barh(
                    y,
                    cost,
                    left=left,
                    height=.40,
                    color=MDT_COLOURS.get(role, "#888888"),
                    edgecolor="#1C2747",
                    linewidth=.45,
                )
                left += cost

            ax.plot(
                [left, left],
                [y-.20, y+.20],
                color="#1C2747",
                linewidth=.8,
            )

        ax.text(
            left + axis_limit*.008,
            y,
            f"£{left:,.0f}",
            va="center",
            fontsize=10,
            color="#1C2747",
        )

    ax.set_xlim(0, axis_limit)
    ax.set_ylim(-.55, 2.55)
    ax.set_yticks(
        [2, 1, 0],
        [row[2] for row in rows],
    )
    ax.xaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"£{x:,.0f}")
    )
    ax.tick_params(
        axis="y", labelsize=11, length=0, pad=8
    )
    ax.tick_params(
        axis="x", labelsize=9, length=0
    )
    ax.set_xlabel(
        "Mean staff cost for 100 patients",
        fontsize=9,
    )

    for spine in ax.spines.values():
        spine.set_visible(False)

    return fig


def mdt_render():
    models = get_models()
    alternatives = (
        "Test of change",
        "Potential pathway",
    )

    if (
        "reference_pathway" not in st.session_state
        or "reference_choices" not in st.session_state
    ):
        reference_reset()

    st.markdown(
        """
        <style>
        .stMainBlockContainer {
            padding:4.5rem 1.4rem 1.5rem !important;
            max-width:1100px;
        }
        .stMainBlockContainer h1 {
            font-size:clamp(26px, 3.2vw, 38px) !important;
            line-height:1.18;
            margin-top:0;
            padding-top:0;
        }
        [data-testid="stButton"] button {
            min-height:58px;
            padding:12px 14px;
        }
        [data-testid="stButton"] button p {
            font-size:1.05rem;
        }
        .st-key-reference_panel {
            position:sticky;
            top:3.25rem;
            z-index:50;
            background:var(--background-color, white);
            padding:8px 0 12px;
            border-bottom:2px solid #009485;
            box-shadow:0 5px 12px rgba(0,0,0,.08);
        }
        .st-key-reference_current
        [data-testid="stImage"] img {
            max-height:min(13vh, 185px);
            object-fit:contain;
        }
        .st-key-reference_alternative
        [data-testid="stImage"] img {
            max-height:min(19vh, 280px);
            object-fit:contain;
        }
        .st-key-reference_bars
        [data-testid="stImage"] img {
            max-height:240px;
            object-fit:contain;
        }
        .reference-legend {
            display:flex;
            flex-wrap:wrap;
            gap:5px 13px;
            font-size:.83rem;
            line-height:1.4;
        }
        .reference-chip {
            display:inline-block;
            width:13px;
            height:13px;
            border:1px solid #1C2747;
            margin-right:4px;
            vertical-align:middle;
        }
        @media(max-height:1100px) {
            .st-key-reference_panel {
                position:static;
            }
        }
        @media(max-width:700px) {
            .stMainBlockContainer {
                padding-left:.8rem !important;
                padding-right:.8rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.spinner("Preparing the pathway comparisons…"):
        baselines = {
            name: mdt_baseline(model)
            for name, model in models.items()
        }

    current = baselines["Current pathway"]

    longest = {
        name: mdt_scenario(
            baselines[name],
            {
                activity: "Longer"
                for activity in MDT_ACTIVITIES
            },
        )
        for name in alternatives
    }

    # A fixed scale covering every permitted configuration.
    axis_limit = max(
        [mdt_total(current)]
        + [
            mdt_total(result)
            for result in longest.values()
        ]
    ) * 1.18

    selected = st.session_state.reference_pathway
    original = baselines[selected]
    choices = st.session_state.reference_choices[selected]
    changed = mdt_scenario(original, choices)

    current_cost = mdt_total(current)
    changed_cost = mdt_total(changed)
    difference = changed_cost - current_cost

    percentage = (
        difference / current_cost * 100
        if current_cost else 0
    )
    adjustment = changed_cost - mdt_total(original)

    # ---------- REFERENCE AND SELECTED ALTERNATIVE ----------

    with st.container(
        key="reference_panel", gap="xsmall"
    ):
        with st.container(
            key="reference_current", gap="xsmall"
        ):
            st.markdown(
                "**Current pathway — fixed reference**"
            )
            st.image(
                mdt_diagram(
                    "Current pathway",
                    current,
                    current,
                ),
                width="stretch",
            )

        for column, name in zip(
            st.columns(2), alternatives
        ):
            with column:
                st.button(
                    name,
                    key=f"reference_path_{name}",
                    width="stretch",
                    type=(
                        "primary"
                        if name == selected
                        else "secondary"
                    ),
                    on_click=reference_select_pathway,
                    args=(name,),
                )

        with st.container(
            key="reference_alternative", gap="xsmall"
        ):
            st.markdown(
                f"**{selected} — your settings**"
            )
            st.image(
                mdt_diagram(
                    selected,
                    changed,
                    longest[selected],
                ),
                width="stretch",
            )

        with st.container(key="reference_bars"):
            fig = reference_cost_chart(
                selected,
                current,
                original,
                changed,
                axis_limit,
            )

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

        roles = sorted({
            mdt_group(role)
            for name in ("Current pathway", selected)
            for role in mdt_roles(models[name])
        })

        legend = (
            '<div class="reference-legend">'
            + "".join(
                '<span><i class="reference-chip" '
                'style="background:'
                + MDT_COLOURS.get(role, "#888888")
                + '"></i>'
                + html.escape(role)
                + "</span>"
                for role in roles
            )
            + "</div>"
        )
        st.markdown(
            legend, unsafe_allow_html=True
        )

        st.markdown(
            f"**Compared with Current pathway: "
            f"£{difference:+,.2f} "
            f"({percentage:+.1f}%)**"
        )
        st.caption(
            f"Your MDT changes: £{adjustment:+,.2f} "
            f"compared with {selected}'s original settings. "
            "All bars use one fixed £ scale."
        )

    # ---------- MDT EXPLANATION ----------

    st.subheader("Explore the MDT activities")
    st.markdown(
        "**What is a multidisciplinary team (MDT)?**"
    )
    st.write(
        "An MDT brings professionals from different specialties "
        "together to review a patient's care. In this model, "
        "a respiratory consultant, cardiology consultant and "
        "nurse coordinator review the patient's case together."
    )
    st.caption(
        "The joint meeting is the MDT review. Onboarding and "
        "patient follow-up are separate activities carried out "
        "by the nurse coordinator."
    )
    st.caption(
        "Choose Shorter, Original or Longer for an activity. "
        "The diagram and cost bars update immediately. "
        "Shorter and Longer are illustrative changes of 25%."
    )

    # ---------- THREE ACTIVITY CONTROLS ----------

    for activity, label in MDT_ACTIVITIES.items():
        bounds = models[selected]["durations"][activity]
        preset = choices[activity]
        factor = MDT_PRESETS[preset]

        with st.container(border=True):
            description, controls = st.columns(
                [2, 3],
                vertical_alignment="center",
            )

            with description:
                st.markdown(f"**{label}**")
                st.caption(
                    f"{bounds[0]*factor:g}–"
                    f"{bounds[1]*factor:g} min per patient"
                )

            with controls:
                for column, option in zip(
                    st.columns(3), MDT_PRESETS
                ):
                    with column:
                        st.button(
                            option,
                            key=(
                                f"reference_choice_{selected}_"
                                f"{activity}_{option}"
                            ),
                            width="stretch",
                            type=(
                                "primary"
                                if option == preset
                                else "secondary"
                            ),
                            on_click=reference_select_preset,
                            args=(activity, option),
                        )

    st.button(
        "Start again",
        key="reference_reset",
        width="stretch",
        on_click=reference_reset,
    )

    st.caption(
        "Fixed: 100 patients, original staff costing bands, "
        "all other activity times and the entire Current pathway."
    )

    # ---------- INACTIVE MODEL SETTINGS ----------

    with st.expander(
        "View model settings — inactive controls"
    ):
        st.slider(
            "Patients",
            1, 500, MDT_PATIENTS,
            disabled=True,
            key="reference_fixed_patients",
        )

        tab_current, tab_alternative = st.tabs([
            "Current pathway — fixed",
            f"{selected} — your settings",
        ])

        for tab, name in (
            (tab_current, "Current pathway"),
            (tab_alternative, selected),
        ):
            with tab:
                st.markdown("#### Staff costing bands")

                for role in mdt_roles(models[name]):
                    st.selectbox(
                        role,
                        list(MDT_RATES),
                        index=list(MDT_RATES).index(
                            mdt_band(role)
                        ),
                        disabled=True,
                        key=f"reference_band_{name}_{role}",
                    )

                st.markdown("#### Activity time ranges")

                for activity, bounds in models[name]["durations"].items():
                    preset = (
                        choices.get(activity, "Original")
                        if name == selected
                        else "Original"
                    )
                    factor = MDT_PRESETS[preset]

                    st.markdown(f"**{activity}**")
                    low, high = st.columns(2)

                    with low:
                        st.number_input(
                            "Minimum (minutes)",
                            value=float(bounds[0]*factor),
                            disabled=True,
                            key=(
                                f"reference_min_{name}_"
                                f"{activity}_{preset}"
                            ),
                        )

                    with high:
                        st.number_input(
                            "Maximum (minutes)",
                            value=float(bounds[1]*factor),
                            disabled=True,
                            key=(
                                f"reference_max_{name}_"
                                f"{activity}_{preset}"
                            ),
                        )

    with st.expander("How to read the comparison"):
        st.write(
            "The Current pathway is the fixed reference. "
            "The middle bar shows the selected alternative "
            "with its original settings. The bottom bar "
            "includes your MDT time changes."
        )
        st.write(
            "The same staff-role colours appear in the "
            "diagrams and bars. Black dividers on the bars "
            "separate activities."
        )
        st.write(
            "Each baseline averages ten simulations of "
            "100 patients. Changes reuse those sampled "
            "journeys and adjust only the selected "
            "activities' times and associated costs. "
            "The original routes and staffing assumptions "
            "are retained."
        )
        st.write(
            "Times are treated as per patient, as in the "
            "original model. For a 15-minute MDT review, "
            "all three professionals contribute 15 minutes "
            "each: 45 staff-minutes in total."
        )
        st.write(
            "Cost differences reflect all pathway assumptions. "
            "Patient waiting times, meeting schedules, staff "
            "availability, care quality and patient outcomes "
            "are not modelled."
        )

    st.divider()
    st.image(
        Image.open(
            Path(__file__).parent / "assets" / "Funders.png"
        ),
        width=400,
    )


mdt_render()