import time
from datetime import time
import requests
from bs4 import BeautifulSoup as bs

from config import CURRENT_YEAR

def get_total_race_timings_results(url:str) -> dict[str:time]:
    """Web scrapes all dereham runners AC results from a totalracetiming website.
    Returns a dictionary with entries in the form {runnerName : runnerTime}
    """
    race_runners = {}

    page = requests.get(url)
    soup = bs(page.content, "html.parser")
    runners = soup.find_all("tr") # gets all 
    for runner in runners:
        runnerstring = runner.decode_contents()

        if ("<td>Dereham Runners AC</td>" in runnerstring) or ("<td>Dereham Runners &amp; AC</td>" in runnerstring):
            name_start_index = runnerstring.find('"Open official result">') + len('"Open official result">')
            name_end_index = runnerstring.find("</b>")
            name = runnerstring[name_start_index:name_end_index].replace("<b>", "")

            time_start_index = runnerstring.find('results-col-chip"> ') + len('results-col-chip"> ')
            chipTime = runnerstring[time_start_index:time_start_index+8]
            chipTime = time.strptime(chipTime, "%H:%M:%S")

            race_runners[name] = chipTime
    
    return race_runners


def get_parkrunners_from_website_text(web_text:str) -> list[str]:
    """Searches through the text to find all Dereham Runenrs who did parkrun,
    and returns a list of these names."""
    endindex = web_text.find("Dereham Runners AC")
    runners = []

    # continue until there's no 'Dereham Runners AC' left in the web text
    while endindex != -1:
        index = endindex
        # Backtrack until there's 2 spaces, as this is the start of the runners name
        spacesfound = 0
        while spacesfound != 2:
            index -= 1
            if web_text[index] == "	":
                spacesfound += 1
        name = web_text[index:endindex].strip().title()
        runners.append(name)
        # remove the runner that's just been sorted from the web text
        web_text = web_text[endindex + 1 :]
        endindex = web_text.find("Dereham Runners AC")

    # Removes leading ''
    return runners[1:]

def get_age_category_from_year(birth_year:int) -> str:
    """Returns the age category for a person born in a particular year
    """
    age = CURRENT_YEAR - birth_year

    if age <= 15:
        return "U15"
    elif age <= 34:
        return "16-34"
    elif age <= 39:
        return "35-39"
    elif age <= 44:
        return "40-44"
    elif age <= 49:
        return "45-49"
    elif age <= 54:
        return "50-54"
    elif age <= 59:
        return "55-59"
    elif age <= 64:
        return "60-64"
    elif age <= 69:
        return "65-69"
    elif age <= 74:
        return "70-74"
    elif age <= 80:
        return "75-80"
    elif age > 80:
        return "80+"
    else: 
        return "Couldn't resolve"
