
from datetime import date

import customtkinter as ctk
import pandas as pd

from Database.RacesTable import RacesTable
from GUI.SearchableComboBox import SearchableComboBox
from GUI.gui_helper_functions import Table, get_runner_dict, label_entry_pair
from config import *
from Database.RunnersTable import RunnersTable
from Database.ResultsTable import ResultsTable

class RunnerViewerTab:

    def __init__(self, parent, db_conn):
        """Sets up all elements within the 'Race Viewer' tab
        """
        self.parent = parent
        self.db_conn = db_conn

        tab_frame = ctk.CTkFrame(parent)
        tab_frame.pack(padx=10, pady=10)

        self.runner_entry = label_entry_pair(tab_frame, SearchableComboBox, text="Select Runner:", font=HEADER2, command=self.load_results)

        self.runner_details = ctk.CTkLabel(parent, text="")
        self.runner_details.pack(padx=10, pady=10)
        
        races_frame = ctk.CTkScrollableFrame(parent, border_width=2)
        columns = ["Name", "Distance", "Date", "Time", "Points"]
        self.table = Table(races_frame, columns)

        self.on_focus()


    def on_focus(self):
        """Ensures the runner selector box options and table display data is up-to-date.
        """
        self.runner_dict = get_runner_dict(self.db_conn)
        self.runner_entry.set_options(self.runner_dict.keys())

        if self.runner_entry.get() != "":
            self.load_results(self.runner_entry.get())

    def load_results(self, runner_choice):
        """Loads the details of all races the selected runner has completed into a table for the user to view.
        """
        runner_id = self.runner_dict[runner_choice]

        races = RacesTable.get_all_by_runner(self.db_conn, runner_id)
        total_points = ResultsTable.get_points_for_runner(self.db_conn, runner_id)
        _, _, gender, birth_year = RunnersTable.get(self.db_conn, runner_id)
        
        self.runner_details.configure(text=f"{gender}, {birth_year} - {len(races)} RACES, {total_points} POINTS", font=HEADER3)

        self.table.clear()
        
        for race_id, name, distance, race_date, _, result_time in races.to_numpy():
            race_date = race_date.strftime(DATE_FORMAT)
            if result_time is not pd.NaT: result_time = result_time.strftime(TIME_FORMAT)
            points = ResultsTable.get_points_for_result(self.db_conn, runner_id, race_id)
            self.table.add_row([name, distance, race_date, result_time, points])
