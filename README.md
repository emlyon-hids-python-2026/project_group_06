# MetroCare Emergency Room Data Analysis

A group project for the HIDS Python Programming course. The assignment is to automate the consolidation and analysis of emergency-room data for the fictional MetroCare Community Hospital, helping its teams understand patient visits and operational performance.

## Team

- Margarida Belo — Email: [maria.liragomes@edu.em-lyon.com]
- Evamaria Castillo Sanchez — Email: [evamaria.castillosanchez@edu.em-lyon.com]
- Synne Masdal — Email: [synne.masdal@edu.em-lyon.com]

## Project objectives

The project is designed to combine the three source files (the hospital visit data and gender-code mapping) into one dataset and export the consolidated data to Excel. It will then answer the assignment's technical and operational questions:

- Report the row and column counts for the original and consolidated datasets.
- List the consolidated column names, show its first and last five rows, and provide descriptive statistics.
- Calculate total visits, visits by gender, the three departments with the most visits, average patient satisfaction, and average waiting time.
- Create charts of visits by gender and by department.
- Export analysis tables to Excel and charts to PNG.

An interactive Streamlit interface is provided as an optional extension to the assignment.

## Data

The assignment's source files are provided separately through the course materials and are not included in this repository. Add the files locally before running the completed analysis.

## Getting started

This project uses [uv](https://docs.astral.sh/uv/) to manage its Python environment and dependencies. Python 3.14 or newer is required.

```bash
uv sync
```

Download the MetroCare source files into `data/`:

```bash
cd scripts
uv run download_data.py
cd ..
```

Run the complete consolidation and analysis pipeline:

```bash
cd scripts
uv run metrocare_pipeline.py
cd ..
```

The pipeline writes the consolidated dataset, analysis results, and charts to
`data/`:

- `HospitalER_Complete.xlsx`
- `MetroCare_Analysis.xlsx`
- `visits_per_gender.png`
- `visits_per_department.png`

## Streamlit dashboard

The dashboard lets hospital employees upload the three source files, review the
consolidated data and analysis, and download the generated Excel files and
charts. Uploaded datasets are processed for the current app session and are not
written to the repository's `data/` folder.

Run the app locally from the repository root:

```bash
uv run streamlit run app.py
```

In the app, upload both semicolon-separated CSV files and the mapping workbook
in `.xlsx` format, then select **Run analysis**. The app creates all results
from the uploaded files; it does not depend on local data files.

### Deploy to Streamlit Community Cloud

1. Push the project to a GitHub repository. The root-level `requirements.txt`
   lists the dashboard's dependencies; source datasets do not need to be
   committed.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create a new
   app and select the repository, branch, and `app.py` as the entry point.
3. In the deployment's advanced settings, select Python 3.14 to match
   `.python-version`, then deploy.
4. Open the deployed app and upload the three source files to run an analysis.

The app is prepared for deployment, but it has not been deployed from this
repository.

## Current status

The repository contains the MetroCare data-consolidation and analysis pipeline
and an optional Streamlit dashboard. The starter demo remains available as a
minimal project smoke test:

```bash
uv run python scripts/demo.py
```

## Project structure

- `data/`: downloaded source files and generated analysis outputs; data files are not committed.
- `scripts/`: data download, consolidation, analysis, and demo scripts.
- `app.py`: optional Streamlit dashboard entry point.
- `requirements.txt`: dependencies for Streamlit Community Cloud.
- `src/project_group_06/`: Python package.
