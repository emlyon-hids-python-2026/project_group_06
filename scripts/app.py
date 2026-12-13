from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from openpyxl.utils.exceptions import InvalidFileException

HOSPITAL_REQUIRED_COLUMNS = {
    "date",
    "patient_id",
    "patient_gender",
    "patient_birthday_year",
    "date_year_admission",
    "date_year_birthday",
    "patient_sat_score_on_20",
    "patient_first_inital",
    "patient_last_name",
    "patient_race",
    "patient_admin_flag",
    "patient_waittime",
    "department_referral",
}
MAPPING_REQUIRED_COLUMNS = {"patient_gender", "patient_gender_description"}
ANALYSIS_NUMERIC_COLUMNS = ("patient_sat_score_on_20", "patient_waittime")


@dataclass
class AnalysisResults:
    part1_shape: tuple[int, int]
    part2_shape: tuple[int, int]
    mapping_shape: tuple[int, int]
    consolidated: pd.DataFrame
    statistics: pd.DataFrame
    gender_counts: pd.Series
    top_departments: pd.Series
    analysis_table: pd.DataFrame
    consolidated_excel: bytes
    analysis_excel: bytes
    gender_chart: bytes
    department_chart: bytes


def _validate_file_extension(filename: str, extension: str, label: str) -> None:
    if Path(filename).suffix.lower() != extension:
        raise ValueError(f"{label} must be an {extension.upper()} file.")


def _validate_columns(
    dataframe: pd.DataFrame, required_columns: set[str], label: str
) -> None:
    missing_columns = sorted(required_columns - set(dataframe.columns))
    if missing_columns:
        missing = ", ".join(missing_columns)
        raise ValueError(f"{label} is missing required columns: {missing}.")


def read_hospital_csv(filename: str, content: bytes, label: str) -> pd.DataFrame:
    _validate_file_extension(filename, ".csv", label)
    try:
        dataframe = pd.read_csv(BytesIO(content), sep=";")
    except (
        UnicodeDecodeError,
        ValueError,
        OSError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
    ) as error:
        raise ValueError(
            f"{label} could not be read as a semicolon-separated CSV file."
        ) from error

    if dataframe.empty:
        raise ValueError(f"{label} contains no data rows.")
    _validate_columns(dataframe, HOSPITAL_REQUIRED_COLUMNS, label)
    return dataframe


def read_mapping_excel(filename: str, content: bytes) -> pd.DataFrame:
    _validate_file_extension(filename, ".xlsx", "Mapping table")
    try:
        dataframe = pd.read_excel(BytesIO(content))
    except (
        BadZipFile,
        ImportError,
        InvalidFileException,
        OSError,
        ValueError,
    ) as error:
        raise ValueError(
            "The mapping table could not be read as an Excel workbook."
        ) from error

    if dataframe.empty:
        raise ValueError("The mapping table contains no data rows.")
    _validate_columns(dataframe, MAPPING_REQUIRED_COLUMNS, "Mapping table")
    return dataframe


def _excel_bytes(dataframe: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False)
    return output.getvalue()


def _chart_png(
    values: pd.Series,
    title: str,
    x_label: str,
    rotation: int,
    figure_size: tuple[int, int],
) -> bytes:
    figure, axis = plt.subplots(figsize=figure_size)
    values.plot(kind="bar", ax=axis)
    axis.set_title(title)
    axis.set_xlabel(x_label)
    axis.set_ylabel("Number of Visits")
    axis.tick_params(axis="x", labelrotation=rotation)
    if rotation:
        for label in axis.get_xticklabels():
            label.set_horizontalalignment("right")
    figure.tight_layout()

    output = BytesIO()
    figure.savefig(output, format="png", dpi=300, bbox_inches="tight")
    plt.close(figure)
    return output.getvalue()


def analyze_data(
    part1: pd.DataFrame, part2: pd.DataFrame, mapping: pd.DataFrame
) -> AnalysisResults:
    for label, dataframe in (
        ("HospitalER-Part1.csv", part1),
        ("HospitalER-Part2.csv", part2),
        ("Mapping_Table_Hospital.xlsx", mapping),
    ):
        if dataframe.empty:
            raise ValueError(f"{label} contains no data rows.")

    _validate_columns(part1, HOSPITAL_REQUIRED_COLUMNS, "HospitalER-Part1.csv")
    _validate_columns(part2, HOSPITAL_REQUIRED_COLUMNS, "HospitalER-Part2.csv")
    _validate_columns(mapping, MAPPING_REQUIRED_COLUMNS, "Mapping table")

    for column in ANALYSIS_NUMERIC_COLUMNS:
        for label, dataframe in (
            ("HospitalER-Part1.csv", part1),
            ("HospitalER-Part2.csv", part2),
        ):
            if not pd.api.types.is_numeric_dtype(dataframe[column]):
                raise ValueError(
                    f"{label} column '{column}' must contain numeric values."
                )
            if not dataframe[column].notna().any():
                raise ValueError(f"{label} column '{column}' contains no numeric data.")

    consolidated = pd.concat([part1, part2], ignore_index=True)
    consolidated = pd.merge(consolidated, mapping, on="patient_gender", how="left")

    gender_counts = consolidated["patient_gender"].value_counts()
    top_departments = consolidated["department_referral"].value_counts().head(3)
    analysis_table = pd.DataFrame(
        [
            ("How many visits were there at the hospital?", len(consolidated)),
            (
                "How many visits per male patient?",
                int((consolidated["patient_gender"] == "M").sum()),
            ),
            (
                "How many visits per female patient?",
                int((consolidated["patient_gender"] == "F").sum()),
            ),
            (
                "What are the top 3 departments with the most visits?",
                str(top_departments.to_dict()),
            ),
            (
                "What is the average patient satisfaction?",
                consolidated["patient_sat_score_on_20"].mean(),
            ),
            (
                "What is the average waiting time?",
                consolidated["patient_waittime"].mean(),
            ),
        ],
        columns=["Question", "Answer"],
    )

    return AnalysisResults(
        part1_shape=part1.shape,
        part2_shape=part2.shape,
        mapping_shape=mapping.shape,
        consolidated=consolidated,
        statistics=consolidated.describe(include="all"),
        gender_counts=gender_counts,
        top_departments=top_departments,
        analysis_table=analysis_table,
        consolidated_excel=_excel_bytes(consolidated),
        analysis_excel=_excel_bytes(analysis_table),
        gender_chart=_chart_png(
            gender_counts,
            "Number of Visits per Gender",
            "Gender",
            0,
            (8, 5),
        ),
        department_chart=_chart_png(
            consolidated["department_referral"].value_counts(),
            "Number of Visits per Department",
            "Department",
            45,
            (10, 6),
        ),
    )


def _read_uploaded_file(uploaded_file, label: str, file_type: str) -> pd.DataFrame:
    if file_type == "csv":
        return read_hospital_csv(uploaded_file.name, uploaded_file.getvalue(), label)
    return read_mapping_excel(uploaded_file.name, uploaded_file.getvalue())


def _show_results(results: AnalysisResults) -> None:
    st.success("Analysis completed successfully.")
    st.caption(
        "Results are based on the most recently submitted files in this session."
    )

    overview_tab, technical_tab, business_tab, visual_tab = st.tabs(
        ["Overview", "Technical analysis", "Business analysis", "Charts & downloads"]
    )

    with overview_tab:
        st.subheader("Dataset dimensions")
        shapes = pd.DataFrame(
            [
                ("HospitalER-Part1.csv", results.part1_shape),
                ("HospitalER-Part2.csv", results.part2_shape),
                ("Mapping_Table_Hospital.xlsx", results.mapping_shape),
                ("Consolidated dataset", results.consolidated.shape),
            ],
            columns=["Dataset", "Rows and columns"],
        )
        st.dataframe(shapes, hide_index=True, use_container_width=True)
        st.subheader("Consolidated data preview")
        st.dataframe(results.consolidated, use_container_width=True)

    with technical_tab:
        st.subheader("Final dataset columns")
        st.write(list(results.consolidated.columns))
        st.subheader("First five rows")
        st.dataframe(results.consolidated.head(5), hide_index=True)
        st.subheader("Last five rows")
        st.dataframe(results.consolidated.tail(5), hide_index=True)
        st.subheader("Statistical description")
        st.dataframe(results.statistics, use_container_width=True)

    with business_tab:
        st.subheader("Hospital visits")
        first_metric, male_metric, female_metric = st.columns(3)
        first_metric.metric("Total visits", f"{len(results.consolidated):,}")
        male_metric.metric(
            "Male visits",
            f"{int((results.consolidated['patient_gender'] == 'M').sum()):,}",
        )
        female_metric.metric(
            "Female visits",
            f"{int((results.consolidated['patient_gender'] == 'F').sum()):,}",
        )

        st.subheader("Top three departments by visits")
        departments = results.top_departments.rename("Visits").rename_axis("Department")
        st.dataframe(departments.reset_index(), hide_index=True)

        satisfaction = results.consolidated["patient_sat_score_on_20"].mean()
        waiting_time = results.consolidated["patient_waittime"].mean()
        satisfaction_metric, waiting_metric = st.columns(2)
        satisfaction_metric.metric(
            "Average patient satisfaction", f"{satisfaction:.2f}"
        )
        waiting_metric.metric("Average waiting time", f"{waiting_time:.2f}")

        st.subheader("Visits by gender code")
        gender_table = results.gender_counts.rename("Visits").rename_axis("Gender")
        st.dataframe(gender_table.reset_index(), hide_index=True)

    with visual_tab:
        gender_column, department_column = st.columns(2)
        with gender_column:
            st.subheader("Visits by gender")
            st.image(results.gender_chart, use_container_width=True)
            st.download_button(
                "Download gender chart",
                results.gender_chart,
                file_name="visits_per_gender.png",
                mime="image/png",
                key="download_gender_chart",
            )
        with department_column:
            st.subheader("Visits by department")
            st.image(results.department_chart, use_container_width=True)
            st.download_button(
                "Download department chart",
                results.department_chart,
                file_name="visits_per_department.png",
                mime="image/png",
                key="download_department_chart",
            )

        st.subheader("Download analysis files")
        st.download_button(
            "Download consolidated dataset (Excel)",
            results.consolidated_excel,
            file_name="HospitalER_Complete.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="download_consolidated_excel",
        )
        st.download_button(
            "Download analysis results (Excel)",
            results.analysis_excel,
            file_name="MetroCare_Analysis.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="download_analysis_excel",
        )


def main() -> None:
    st.set_page_config(
        page_title="MetroCare Hospital – Data Analysis Dashboard",
        page_icon="🏥",
        layout="wide",
    )
    st.title("MetroCare Hospital – Data Analysis Dashboard")
    st.write(
        "Upload the three MetroCare source files to consolidate hospital visits, "
        "review technical and operational insights, and download the results."
    )

    with st.form("metrocare_upload_form"):
        part1_file = st.file_uploader(
            "HospitalER-Part1.csv", type=["csv"], key="part1_upload"
        )
        part2_file = st.file_uploader(
            "HospitalER-Part2.csv", type=["csv"], key="part2_upload"
        )
        mapping_file = st.file_uploader(
            "Mapping_Table_Hospital.xlsx", type=["xlsx"], key="mapping_upload"
        )
        submitted = st.form_submit_button("Run analysis", type="primary")

    if submitted:
        st.session_state.pop("analysis_results", None)
        st.session_state.pop("analysis_error", None)

        missing_files = [
            label
            for label, uploaded_file in (
                ("HospitalER-Part1.csv", part1_file),
                ("HospitalER-Part2.csv", part2_file),
                ("Mapping_Table_Hospital.xlsx", mapping_file),
            )
            if uploaded_file is None
        ]
        if missing_files:
            st.session_state.analysis_error = (
                "Please upload all three required files: " + ", ".join(missing_files)
            )
        else:
            try:
                part1 = _read_uploaded_file(part1_file, "HospitalER-Part1.csv", "csv")
                part2 = _read_uploaded_file(part2_file, "HospitalER-Part2.csv", "csv")
                mapping = _read_uploaded_file(
                    mapping_file, "Mapping_Table_Hospital.xlsx", "xlsx"
                )
                st.session_state.analysis_results = analyze_data(part1, part2, mapping)
            except (ImportError, OSError, TypeError, ValueError) as error:
                st.session_state.analysis_error = str(error)

    if error := st.session_state.get("analysis_error"):
        st.error(error)

    if results := st.session_state.get("analysis_results"):
        _show_results(results)


if __name__ == "__main__":
    main()
