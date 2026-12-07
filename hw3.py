from data import CountyDemographics


# Part 1 - Total Population

# Purpose: compute the total 2014 population of a group of counties.
# Input: counties, a list of CountyDemographics objects (may be empty)
# Output: the sum of the "2014 Population" values as an int
def population_total(counties: list[CountyDemographics]) -> int:
    total = 0
    for county in counties:
        total += county.population['2014 Population']
    return total


# Part 2 - Filter By State

# Purpose: select the counties that belong to a given state.
# Input: counties, a list of CountyDemographics objects;
#        state, a two-letter state abbreviation such as "CA"
# Output: a new list of the CountyDemographics objects whose state matches
def filter_by_state(counties: list[CountyDemographics], state: str) -> list[CountyDemographics]:
    newList = []
    for county in counties:
        if county.state == state:
            newList.append(county)
    return newList


# Part 3 - Calculate Sub-Populations

# Purpose: estimate how many people in the counties have a given education level.
# Input: counties, a list of CountyDemographics; key, an education dictionary key
# Output: total estimated 2014 sub-population as a float (0 if the key is missing)
def population_by_education(counties: list[CountyDemographics], key: str) -> float:
    total = 0.0
    for county in counties:
        percent = county.education.get(key, 0)
        total += county.population['2014 Population'] * percent / 100
    return total


# Purpose: estimate how many people in the counties belong to a given ethnicity group.
# Input: counties, a list of CountyDemographics; key, an ethnicities dictionary key
# Output: total estimated 2014 sub-population as a float (0 if the key is missing)
def population_by_ethnicity(counties: list[CountyDemographics], key: str) -> float:
    total = 0.0
    for county in counties:
        percent = county.ethnicities.get(key, 0)
        total += county.population['2014 Population'] * percent / 100
    return total


# Purpose: estimate how many people in the counties live below the poverty level.
# Input: counties, a list of CountyDemographics
# Output: total estimated 2014 sub-population as a float
def population_below_poverty_level(counties: list[CountyDemographics]) -> float:
    total = 0.0
    for county in counties:
        percent = county.income['Persons Below Poverty Level']
        total += county.population['2014 Population'] * percent / 100
    return total


# Part 4 - Calculate Overall Percentages

# Purpose: find the overall percentage of the counties' population with a given education level.
# Input: counties, a list of CountyDemographics; key, an education dictionary key
# Output: overall 2014 percentage as a float (0 if the list is empty or the key is missing)
def percent_by_education(counties: list[CountyDemographics], key: str) -> float:
    total = population_total(counties)
    if total == 0:
        return 0
    return 100 * population_by_education(counties, key) / total


# Purpose: find the overall percentage of the counties' population in a given ethnicity group.
# Input: counties, a list of CountyDemographics; key, an ethnicities dictionary key
# Output: overall 2014 percentage as a float (0 if the list is empty or the key is missing)
def percent_by_ethnicity(counties: list[CountyDemographics], key: str) -> float:
    total = population_total(counties)
    if total == 0:
        return 0
    return 100 * population_by_ethnicity(counties, key) / total


# Purpose: find the overall percentage of the counties' population below the poverty level.
# Input: counties, a list of CountyDemographics
# Output: overall 2014 percentage as a float (0 if the list is empty)
def percent_below_poverty_level(counties: list[CountyDemographics]) -> float:
    total = population_total(counties)
    if total == 0:
        return 0
    return 100 * population_below_poverty_level(counties) / total


# Part 5 - Filter Counties by Demographic Thresholds

# Purpose: find counties with an education percentage above a threshold.
# Input: counties, a list of CountyDemographics; key, an education dictionary key;
#        threshold, a percentage
# Output: list of counties whose education[key] is strictly greater than threshold
def education_greater_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.education and county.education[key] > threshold:
            result.append(county)
    return result


# Purpose: find counties with an education percentage below a threshold.
# Input: counties, a list of CountyDemographics; key, an education dictionary key;
#        threshold, a percentage
# Output: list of counties whose education[key] is strictly less than threshold
def education_less_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.education and county.education[key] < threshold:
            result.append(county)
    return result


# Purpose: find counties with an ethnicity percentage above a threshold.
# Input: counties, a list of CountyDemographics; key, an ethnicities dictionary key;
#        threshold, a percentage
# Output: list of counties whose ethnicities[key] is strictly greater than threshold
def ethnicity_greater_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.ethnicities and county.ethnicities[key] > threshold:
            result.append(county)
    return result


# Purpose: find counties with an ethnicity percentage below a threshold.
# Input: counties, a list of CountyDemographics; key, an ethnicities dictionary key;
#        threshold, a percentage
# Output: list of counties whose ethnicities[key] is strictly less than threshold
def ethnicity_less_than(counties: list[CountyDemographics], key: str, threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if key in county.ethnicities and county.ethnicities[key] < threshold:
            result.append(county)
    return result


# Purpose: find counties with a poverty percentage above a threshold.
# Input: counties, a list of CountyDemographics; threshold, a percentage
# Output: list of counties whose "Persons Below Poverty Level" is strictly greater than threshold
def below_poverty_level_greater_than(counties: list[CountyDemographics], threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if county.income['Persons Below Poverty Level'] > threshold:
            result.append(county)
    return result


# Purpose: find counties with a poverty percentage below a threshold.
# Input: counties, a list of CountyDemographics; threshold, a percentage
# Output: list of counties whose "Persons Below Poverty Level" is strictly less than threshold
def below_poverty_level_less_than(counties: list[CountyDemographics], threshold: float) -> list[CountyDemographics]:
    result = []
    for county in counties:
        if county.income['Persons Below Poverty Level'] < threshold:
            result.append(county)
    return result