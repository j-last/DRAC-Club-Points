import pandas as pd
import json
from datetime import time

from helper_functions import get_age_category_from_year
from Database.RacesTable import RacesTable
from Database.RunnersTable import RunnersTable
from config import *

class ResultsTable:

    @staticmethod
    def create_table(conn):
        """Creates the 'results' database table
        """
        conn.execute("""
            CREATE TABLE IF NOT EXISTS results (
                runner_id INTEGER NOT NULL,
                race_id INTEGER NOT NULL,
                result_time TIME,
                PRIMARY KEY (runner_id, race_id),
                FOREIGN KEY (runner_id) REFERENCES runners(runner_id) ON DELETE CASCADE,
                FOREIGN KEY (race_id) REFERENCES races(race_id) ON DELETE CASCADE   
            );""")
        conn.commit()
    
    @staticmethod
    def add_entry(conn, runner_id:int, race_id:int, result_time:time|None):
        """Adds a runner, race, time triple into the 'results' database table.
        """
        if result_time is not None: time_str = result_time.strftime(TIME_FORMAT)
        else: time_str = None
        conn.execute("""
            INSERT OR REPLACE INTO results 
            (runner_id, race_id, result_time)
            VALUES (?, ?, ?)
            """, [runner_id, race_id, time_str])
        conn.commit()

    @staticmethod
    def get_all(db_conn) -> pd.DataFrame:
        """Returns a dataframe of the 'results' database table.

        Headings: (race_id, runner_id, result_time)
        """
        races = pd.read_sql("""
            SELECT * 
            FROM results""", 
            db_conn)
        races['result_time'] = pd.to_datetime(races['result_time'], format=TIME_FORMAT, errors="coerce")
        return races
    
    @staticmethod
    def get(db_conn, runner_id:int, race_id:int) -> time:
        """Returns a specific result from the 'results' database table

        (result_time)
        """
        result_time = pd.read_sql(f"""
            SELECT result_time 
            FROM results
            WHERE runner_id={runner_id} AND race_id={race_id}""", 
            db_conn).to_numpy()[0][0]
        
        if result_time is not None: result_time = time.strptime(result_time, TIME_FORMAT)
        return result_time
    
    @staticmethod
    def get_points_for_result(db_conn, runner_id:int, race_id:int) -> int:
        """Returns the number of points a result yields.
        """
        result_time = ResultsTable.get(db_conn, runner_id, race_id)
        name, distance, date, points = RacesTable.get(db_conn, race_id)
        firstname, lastname, gender, birth_year = RunnersTable.get(db_conn, runner_id)
        age_category = get_age_category_from_year(int(birth_year))
        print(age_category)

        if points is not None: 
            return points
        
        standards = open("Standards.json")
        data = json.load(standards)
        standards.close()
        key = gender[0] + age_category
        if gender[0] == "F":
            key = "W" + age_category

        # The json data contains the 100% time
        # The different tiers of points are percentages of this time
        standard_100_time = time.strptime(data[key][distance.lower()[:4]], "%H.%M.%S")
        standard_100_time_secs = 60*60*standard_100_time.hour + 60*standard_100_time.minute + standard_100_time.second
        standards = []
        for percentage in STANDARD_PERCENTAGES:
            standard_time_secs = round(standard_100_time_secs / percentage)
            hours, mins = divmod(standard_time_secs, 3600)
            mins, seconds = divmod(mins, 60)
            standards.append(time(hour=hours, minute=mins, second=seconds))

        print(f"standards {standards}")

        # Minimum points for a marathon is 8, and only 2 standard times
        if distance.lower()[:4] == "mara":
            points = 8
        else:
            points = 4

        for standard_time in standards:
            if result_time <= standard_time:
                points += 1
        return points
    
    @staticmethod
    def get_points_for_runner(db_conn, runner_id:int) -> int:
        """Returns the total number of points a runner has
        """
        total_points = 0

        races = RacesTable.get_all_by_runner(db_conn, runner_id)

        for race_id in races["race_id"]:
            total_points += ResultsTable.get_points_for_result(db_conn, runner_id, race_id)

        # If the runner is a junior then 1 parkrun = 1 point, up to 10 parkruns/points
        _, _, _, age_cat = RunnersTable.get(db_conn, runner_id)
        if age_cat == "U17":
            total_points += min(10, len(races[races["race_name"] == "parkrun"]))
        
        return total_points

    @staticmethod
    def result_exists(db_conn, runner_id:int, race_id:int) -> bool:
        """Returns True if the runner has completed that race, otherwise False.
        """
        races = pd.read_sql(f"""
            SELECT *
            FROM results
            WHERE runner_id = '{runner_id}' AND race_id = '{race_id}';
            """, db_conn)
        
        if len(races) > 0:
            return True
        else:
            return False

    @staticmethod
    def delete_entry(db_conn, runner_id:int, race_id:int) -> bool:
        if ResultsTable.result_exists(db_conn, runner_id, race_id):
            db_conn.execute(
            """
            DELETE FROM results
            WHERE race_id = ? AND runner_id = ?;
            """,
            (race_id, runner_id),
            )
            db_conn.commit()
            return True
        else:
            return False

