import os
import tempfile
import unittest
from types import SimpleNamespace

import hw4

BACH = "Education.Bachelor's Degree or Higher"
HS = "Education.High School or Higher"
POV = "Income.Persons Below Poverty Level"
HISP = "Ethnicities.Hispanic or Latino"


def make_county(name: str, state: str, pop: int, bach: float, hs: float,
                pov: float, hisp: float) -> SimpleNamespace:
    """Purpose: build a small stand-in county with only the attributes
    the hw3/hw4 functions use."""
    return SimpleNamespace(
        county=name,
        state=state,
        population={"2014 Population": pop},
        education={"Bachelor's Degree or Higher": bach,
                   "High School or Higher": hs},
        ethnicities={"Hispanic or Latino": hisp},
        income={"Persons Below Poverty Level": pov},
    )


#                      name state  pop  bach   hs   pov  hisp
A = make_county("A", "CA", 1000, 60.0, 90.0, 10.0, 10.0)
B = make_county("B", "CA", 3000, 40.0, 70.0, 20.0, 10.0)
C = make_county("C", "TX", 0, 20.0, 80.0, 30.0, 50.0)
D = make_county("D", "NY", 500, 10.0, 60.0, 40.0, 40.0)
ALL = [A, B, C, D]


class TestParseOperation(unittest.TestCase):
    def test_display(self):
        self.assertEqual(hw4.parse_operation("display"), ("display", []))

    def test_filter_gt(self):
        self.assertEqual(hw4.parse_operation(f"filter-gt:{BACH}:60"),
                         ("filter-gt", [BACH, 60.0]))

    def test_extra_spaces(self):
        self.assertEqual(hw4.parse_operation(f"  filter-lt : {POV} : 5 "),
                         ("filter-lt", [POV, 5.0]))

    def test_filter_state(self):
        self.assertEqual(hw4.parse_operation("filter-state:CA"),
                         ("filter-state", ["CA"]))

    def test_field_with_comma(self):
        f = "Ethnicities.White Alone, not Hispanic or Latino"
        self.assertEqual(hw4.parse_operation(f"percent:{f}"),
                         ("percent", [f]))

    def test_unknown_operation(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation("explode")

    def test_wrong_arg_count(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation("display:extra")
        with self.assertRaises(ValueError):
            hw4.parse_operation(f"filter-gt:{BACH}")

    def test_unsupported_field(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation("percent:Education.Nope")
        with self.assertRaises(ValueError):
            hw4.parse_operation(f"filter-gt:{BACH.lower()}:5")

    def test_bad_number(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation(f"filter-gt:{BACH}:abc")

    def test_missing_state(self):
        with self.assertRaises(ValueError):
            hw4.parse_operation("filter-state:")


class TestSplitField(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(hw4.split_field(HS),
                         ("Education", "High School or Higher"))

    def test_comma_in_key(self):
        self.assertEqual(
            hw4.split_field("Ethnicities.White Alone, not Hispanic or Latino"),
            ("Ethnicities", "White Alone, not Hispanic or Latino"))


class TestFieldGreaterThan(unittest.TestCase):
    def test_education_is_strict(self):
        # B is exactly 40, so it must not be included
        self.assertEqual(hw4.field_greater_than(ALL, BACH, 40.0), [A])

    def test_income(self):
        self.assertEqual(hw4.field_greater_than(ALL, POV, 20.0), [C, D])

    def test_ethnicity(self):
        self.assertEqual(hw4.field_greater_than(ALL, HISP, 40.0), [C])

    def test_empty_result(self):
        self.assertEqual(hw4.field_greater_than(ALL, BACH, 99.0), [])

    def test_original_unchanged(self):
        hw4.field_greater_than(ALL, BACH, 40.0)
        self.assertEqual(len(ALL), 4)


class TestFieldLessThan(unittest.TestCase):
    def test_education_is_strict(self):
        self.assertEqual(hw4.field_less_than(ALL, BACH, 40.0), [C, D])

    def test_income(self):
        self.assertEqual(hw4.field_less_than(ALL, POV, 20.0), [A])

    def test_ethnicity(self):
        self.assertEqual(hw4.field_less_than(ALL, HISP, 40.0), [A, B])

    def test_chained(self):
        first = hw4.field_greater_than(ALL, BACH, 30.0)      # [A, B]
        self.assertEqual(hw4.field_less_than(first, HS, 80.0), [B])


class TestFieldSubpopulation(unittest.TestCase):
    def test_education(self):
        # 1000*0.60 + 3000*0.40 = 1800
        self.assertAlmostEqual(hw4.field_subpopulation([A, B], BACH), 1800.0)

    def test_income(self):
        # 1000*0.10 + 3000*0.20 = 700
        self.assertAlmostEqual(hw4.field_subpopulation([A, B], POV), 700.0)

    def test_ethnicity(self):
        # 1000*0.10 + 3000*0.10 = 400
        self.assertAlmostEqual(hw4.field_subpopulation([A, B], HISP), 400.0)

    def test_empty_list(self):
        self.assertEqual(hw4.field_subpopulation([], POV), 0)


class TestFieldPercent(unittest.TestCase):
    def test_weighted_not_average(self):
        # 700 / 4000 * 100 = 17.5 (a plain average of 10 and 20 would be 15)
        self.assertAlmostEqual(hw4.field_percent([A, B], POV), 17.5)

    def test_education(self):
        # 1800 / 4000 * 100 = 45
        self.assertAlmostEqual(hw4.field_percent([A, B], BACH), 45.0)

    def test_zero_population(self):
        with self.assertRaises(ValueError):
            hw4.field_percent([C], POV)

    def test_empty_list(self):
        with self.assertRaises(ValueError):
            hw4.field_percent([], POV)


class TestReadOperations(unittest.TestCase):
    def write_file(self, text: str) -> str:
        f = tempfile.NamedTemporaryFile("w", suffix=".ops", delete=False)
        f.write(text)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_blank_lines_skipped_numbers_kept(self):
        path = self.write_file("display\n\n   \nfilter-state:CA\n")
        self.assertEqual(hw4.read_operations(path),
                         [(1, "display"), (4, "filter-state:CA")])

    def test_missing_file(self):
        with self.assertRaises(OSError):
            hw4.read_operations("no_such_file.ops")


class TestFormatCounty(unittest.TestCase):
    def test_name_and_state(self):
        self.assertTrue(hw4.format_county(A).startswith("A, CA"))

    def test_contains_numbers(self):
        text = hw4.format_county(A)
        self.assertIn("2014 Population: 1000", text)
        self.assertIn("Bachelor's Degree or Higher: 60.0", text)


class TestExecuteOperation(unittest.TestCase):
    def test_filter_state(self):
        current, out = hw4.execute_operation("filter-state", ["CA"], ALL)
        self.assertEqual(current, [A, B])
        self.assertEqual(out, ["Filter: state == CA (2 entries)"])

    def test_filter_gt(self):
        current, out = hw4.execute_operation("filter-gt", [BACH, 40.0], ALL)
        self.assertEqual(current, [A])
        self.assertEqual(out, [f"Filter: {BACH} gt 40 (1 entries)"])

    def test_filter_lt(self):
        current, out = hw4.execute_operation("filter-lt", [BACH, 40.0], ALL)
        self.assertEqual(current, [C, D])
        self.assertEqual(out, [f"Filter: {BACH} lt 40 (2 entries)"])

    def test_non_filter_keeps_list(self):
        current, out = hw4.execute_operation("population-total", [], [A, B])
        self.assertEqual(current, [A, B])
        self.assertEqual(out, ["2014 population: 4000"])

    def test_percent_zero_population(self):
        with self.assertRaises(ValueError):
            hw4.execute_operation("percent", [POV], [])

    def test_unknown_operation(self):
        with self.assertRaises(ValueError):
            hw4.execute_operation("nope", [], ALL)


if __name__ == "__main__":
    unittest.main()