import time
from datetime import time
import requests
from bs4 import BeautifulSoup as bs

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
            #print(runnerstring)
            name_start_index = runnerstring.find('"Open official result">') + len('"Open official result">')
            name_end_index = runnerstring.find("</b>")
            name = runnerstring[name_start_index:name_end_index].replace("<b>", "")

            time_start_index = runnerstring.find('results-col-chip"> ') + len('results-col-chip"> ')
            chipTime = runnerstring[time_start_index:time_start_index+8]
            chipTime = time.strptime(chipTime, "%H:%M:%S")

            race_runners[name] = chipTime
    
    return race_runners
