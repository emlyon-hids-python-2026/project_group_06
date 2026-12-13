import unittest
from io import BytesIO

import pandas as pd

from app import analyze_data, read_hospital_csv, read_mapping_excel

HOSPITAL_COLUMNS = [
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
]


def make_hospital_data(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=HOSPITAL_COLUMNS)


class DashboardDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.part1 = make_hospital_data(
            [
                {
                    "date": "01/01/2025 09:00",
                    "patient_id": 1,
                    "patient_gender": "M",
                    "patient_birthday_year": 1980,
                    "date_year_admission": 2025,
                    "date_year_birthday": 1980,
                    "patient_sat_score_on_20": 12,
                    "patient_first_inital": "A",
                    "patient_last_name": "Patient",
                    "patient_race": "Race A",
                    "patient_admin_flag": 0,
                    "patient_waittime": 20,
                    "department_referral": "General Practice",
                }
            ]
        )
        self.part2 = make_hospital_data(
            [
                {
                    "date": "02/01/2025 10:00",
                    "patient_id": 2,
                    "patient_gender": "F",
                    "patient_birthday_year": 1990,
                    "date_year_admission": 2025,
                    "date_year_birthday": 1990,
                    "patient_sat_score_on_20": 16,
                    "patient_first_inital": "B",
                    "patient_last_name": "Patient",
                    "patient_race": "Race B",
                    "patient_admin_flag": 0,
                    "patient_waittime": 40,
                    "department_referral": "Orthopedics",
                }
            ]
        )
        self.mapping = pd.DataFrame(
            {
                "patient_gender": ["M", "F"],
                "patient_gender_description": ["Male", "Female"],
            }
        )

    def test_analysis_preserves_pipeline_outputs_and_builds_downloads(self) -> None:
        results = analyze_data(self.part1, self.part2, self.mapping)

        self.assertEqual(results.part1_shape, (1, 13))
        self.assertEqual(results.part2_shape, (1, 13))
        self.assertEqual(results.consolidated.shape, (2, 14))
        self.assertEqual(
            results.consolidated["patient_gender_description"].tolist(),
            ["Male", "Female"],
        )
        self.assertEqual(results.gender_counts.to_dict(), {"M": 1, "F": 1})
        self.assertEqual(
            results.top_departments.to_dict(),
            {"General Practice": 1, "Orthopedics": 1},
        )
        self.assertEqual(results.analysis_table.iloc[0, 1], 2)
        self.assertEqual(results.analysis_table.iloc[1, 1], 1)
        self.assertEqual(results.analysis_table.iloc[2, 1], 1)
        self.assertEqual(results.analysis_table.iloc[4, 1], 14)
        self.assertEqual(results.analysis_table.iloc[5, 1], 30)
        self.assertTrue(results.consolidated_excel.startswith(b"PK"))
        self.assertTrue(results.analysis_excel.startswith(b"PK"))
        self.assertTrue(results.gender_chart.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertTrue(results.department_chart.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_csv_upload_rejects_missing_required_columns(self) -> None:
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            read_hospital_csv(
                "hospital.csv", b"patient_id;patient_gender\n1;M\n", "Part 1"
            )

    def test_csv_upload_reads_semicolon_delimited_data(self) -> None:
        content = self.part1.to_csv(index=False, sep=";").encode("utf-8")

        loaded = read_hospital_csv("hospital.csv", content, "Part 1")

        self.assertEqual(loaded.shape, (1, 13))
        self.assertEqual(loaded.loc[0, "patient_gender"], "M")

    def test_excel_upload_reads_mapping_workbook(self) -> None:
        content = BytesIO()
        self.mapping.to_excel(content, index=False)

        loaded = read_mapping_excel("mapping.xlsx", content.getvalue())

        self.assertEqual(loaded.shape, (2, 2))
        self.assertEqual(loaded.loc[0, "patient_gender_description"], "Male")

    def test_excel_upload_rejects_invalid_workbook(self) -> None:
        with self.assertRaisesRegex(ValueError, "could not be read"):
            read_mapping_excel("mapping.xlsx", b"not an Excel workbook")

    def test_analysis_rejects_empty_hospital_data(self) -> None:
        with self.assertRaisesRegex(ValueError, "contains no data rows"):
            analyze_data(self.part1.iloc[0:0], self.part2, self.mapping)


if __name__ == "__main__":
    unittest.main()
