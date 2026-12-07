import sys
import build_data
import hw3
from data import CountyDemographics

FIELDS = {"Education.Bachelor's Degree or Higher",
        "Education.High School or Higher",
        "Ethnicities.American Indian and Alaska Native Alone",
        "Ethnicities.Asian Alone",
        "Ethnicities.Black Alone",
        "Ethnicities.Hispanic or Latino",
        "Ethnicities.Native Hawaiian and Other Pacific Islander Alone",
        "Ethnicities.Two or More Races",
        "Ethnicities.White Alone",
        "Ethnicities.White Alone, not Hispanic or Latino",
        "Income.Persons Below Poverty Level"
    }

ARG_COUNTS = {"display": 0, 
              "filter-state": 1, 
              "filter-gt": 2, 
              "filter-lt": 2, 
              "population-total": 0, 
              "population": 1, 
              "percent": 1}

def parse_operation(line: str) -> tuple[str, list[str | float]]:
    """Purpose: break one line of operation into multiple parts"""
    temp = line.strip().split(":")
    for i in range(len(temp)):
        temp[i] = temp[i].strip()

    name = temp[0]
    args = temp[1:]

    if name not in ARG_COUNTS:
        raise ValueError("Name is invalid")
    if len(args) != ARG_COUNTS[name]:
        raise ValueError(f"Must have {ARG_COUNTS[name]} amount of arguments, only received {len(args)}")
    if name == "filter-lt" or name == "filter-gt":
        if args[0] not in FIELDS:
            raise ValueError("Field is unsupported")
        try:
            tempFloat = float(args[1])
            args[1] = tempFloat
        except ValueError:
            raise ValueError("Number is invalid")
    elif name == "population" or name == "percent":
        if args[0] not in FIELDS:
            raise ValueError("Field is unsupported")
    elif name == "filter-state":
        if args[0] == "":
            raise ValueError("Missing state abbreviation")
    
    return(name, args)

def read_operations(path: str) -> list[tuple[int, str]]:
    """Purpose: read through file and return list of operations"""
    resultsList = []
    with open(path) as f:
        for number, line in enumerate(f, start=1):
            checkVar = line.strip()
            if checkVar == "":
                continue
            resultsList.append((number, checkVar))
            
    return resultsList

def split_field(field: str) -> tuple[str, str]:
    """Purpose: splitting up a field and returning a tuple of the split fields"""
    fieldSplit = field.split(".", maxsplit=1)
    return (fieldSplit[0], fieldSplit[1])

def field_greater_than(counties: list[CountyDemographics], field: str, threshold: float) -> list[CountyDemographics]:
    """Purpose: Returns a list of counties where they are greater than the field specified"""
    section, key = split_field(field)
    if section == "Education":
        return hw3.education_greater_than(counties, key, threshold)
    elif section == "Ethnicities":
        return hw3.ethnicity_greater_than(counties, key, threshold)
    elif section == "Income":
        return hw3.below_poverty_level_greater_than(counties, threshold)
    else:
        raise ValueError("Field is unsupported")

def field_less_than(counties: list[CountyDemographics], field: str, threshold: float) -> list[CountyDemographics]:
    """Purpose: Returns a list of counties where they are less than the field specified"""
    section, key = split_field(field)
    if section == "Education":
        return hw3.education_less_than(counties, key, threshold)
    elif section == "Ethnicities":
        return hw3.ethnicity_less_than(counties, key, threshold)
    elif section == "Income":
        return hw3.below_poverty_level_less_than(counties, threshold)
    else:
        raise ValueError("Field is unsupported")

def field_subpopulation(counties: list[CountyDemographics], field: str) -> float:
    """Purpose: Return the subpopulation of a specified field"""
    section, key = split_field(field)
    if section == "Education":
        return hw3.population_by_education(counties, key)
    elif section == "Ethnicities":
        return hw3.population_by_ethnicity(counties, key)
    elif section == "Income":
        return hw3.population_below_poverty_level(counties)
    else:
        raise ValueError("Field is unsupported")

def field_percent(counties: list[CountyDemographics], field: str) -> float:
    """Purpose: Returns the population-weighted percentage of a specified field"""
    section, key = split_field(field)
    if hw3.population_total(counties) == 0:
        raise ValueError("Total population is zero")
    if section == "Education":
        return hw3.percent_by_education(counties, key)
    elif section == "Ethnicities":
        return hw3.percent_by_ethnicity(counties, key)
    elif section == "Income":
        return hw3.percent_below_poverty_level(counties)
    else:
        raise ValueError("Field is unsupported")

def format_county(county: CountyDemographics) -> str:
    """Purpose: build a readable multi-line description of one county,
    including its name, state, and all demographic information."""
    lines = [f"{county.county}, {county.state}"]
    sections = [
        ("Population", county.population),
        ("Education", county.education),
        ("Ethnicities", county.ethnicities),
        ("Income", county.income),
    ]
    for heading, data in sections:
        lines.append(f"  {heading}:")
        for key, value in data.items():
            lines.append(f"    {key}: {value}")
    return "\n".join(lines)

def execute_operation(name: str, args: list[str | float], current: list[CountyDemographics]) -> tuple[list[CountyDemographics], list[str]]:
    """Purpose: run one parsed operation on the current list of counties.
    Returns the new current list (only filters change it) and the lines to print."""
    if name == "display":
        return (current, [format_county(county) for county in current])
    elif name == "filter-state":
        newList = hw3.filter_by_state(current, args[0])
        return (newList, [f"Filter: state == {args[0]} ({len(newList)} entries)"])
    elif name == "filter-gt":
        newList = field_greater_than(current, args[0], args[1])
        return (newList, [f"Filter: {args[0]} gt {args[1]:g} ({len(newList)} entries)"])
    elif name == "filter-lt":
        newList = field_less_than(current, args[0], args[1])
        return (newList, [f"Filter: {args[0]} lt {args[1]:g} ({len(newList)} entries)"])
    elif name == "population-total":
        return (current, [f"2014 population: {hw3.population_total(current)}"])
    elif name == "population":
        return (current, [f"2014 {args[0]} population: {field_subpopulation(current, args[0])}"])
    elif name == "percent":
        return (current, [f"2014 {args[0]} percentage: {field_percent(current, args[0])}"])
    else:
        raise ValueError(f"Unknown operation '{name}'")

def main() -> None:
    """Purpose: read an operations file named on the command line and
    execute each operation in order on the county data."""
    if len(sys.argv) != 2:
        print("Usage: python hw4.py <operations file>")
        return
    path = sys.argv[1]
    try:
        operations = read_operations(path)
    except OSError as e:
        print(f"Error: cannot open '{path}': {e}")
        return

    counties = build_data.get_data()
    print(f"{len(counties)} entries loaded")
    current = counties
    for number, text in operations:
        try:
            name, args = parse_operation(text)
            current, output = execute_operation(name, args, current)
        except ValueError as e:
            print(f"Error on line {number}: {e}")
            continue
        for line in output:
            print(line)


if __name__ == "__main__":
    main()