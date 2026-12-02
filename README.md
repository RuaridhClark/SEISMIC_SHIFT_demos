# SEISMIC SHIFT Breathlessness Pathway Simulator

A Streamlit application for modelling and comparing alternative configurations of a breathlessness diagnostic pathway.

Developed as part of the SEISMIC SHIFT project in collaboration with NHS Lanarkshire, the simulator explores the operational and economic implications of pathway redesign for patients presenting with undifferentiated breathlessness.

This software supports the analyses presented in the paper: *Healthcare redesign for an undifferentiated symptom: Evidence from a breathlessness multidisciplinary team pathway*.

## Overview
This application simulates pathways for patients presenting with breathlessness in NHS Lanarkshire.

A Discrete Event Simulation (DES) model is used to evaluate alternative service configurations. Users can modify pathway activity durations, assign workforce roles to NHS pay bands, and estimate workforce costs associated with different pathway designs.

Features:
- Simulate patient flow through a breathlessness pathway  
- Adjust **activity durations** (min–max time ranges)  
- Assign **staff roles to NHS pay bands**  
- Estimate **staff time and cost per activity**  
- Compare **previous simulation runs**  

## How the Simulation Works
The application uses discrete-event simulation (DES) to model the resources and activities involved in a multidisciplinary breathlessness pathway.

Key assumptions include:
- Transitions between activities are determined by pathway probabilities.
- Transition probabilities are based on findings from a 2024 NHS Lanarkshire test of change reported in the paper.
- Activity durations vary within user-defined minimum and maximum bounds.
- Activities are assigned to staff groups with associated costs.
- Multiple simulation replications are performed to estimate average outcomes.

## Installation
Prerequisites: Python 3.10 or later

Install required packages from the repository directory:
pip install -r requirements.txt

## Running the Application
From the repository directory, launch the Streamlit application using: streamlit run pathwaymodel_NHSL_kiosk.py

Streamlit will automatically open the application in your default web browser.

## Acknowledgements
This work was developed within the SEISMIC SHIFT project in collaboration with NHS Lanarkshire. The authors acknowledge the contributions of clinical, managerial, and operational stakeholders who informed development of the breathlessness pathway and associated simulation model.