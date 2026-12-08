README:

This system takes a fieldwork file, fits the corner points to an online database polygon and computes search points.
Python Version 3.7.0

Dependencies: pip install pandas numpy matplotlib shapely requests pillow
To run: python Main.py

List of files:
Anchor.py
AssignPoints.py
Filter.py
Main.py
PlotResults.py
Query.py
[Folder] Data
  -  [Folder] JobName
README.md


You will have the option to make a new job or to continue working on a previous one. If you select the "make a new job" option, the system will automatically make a folder with the job name in the right folder. The user must add their fieldwork file into the folder and name it fieldwork.csv. 

Then, return to the system and choose option 2: make search points for an existing job. 

-->
Fieldwork with search points saved to .../Data/JobName/fieldwork_with_search.csv

The system run is now over. Navigate to your job folder (.../Data/Job123) to see the new filtered fieldwork file and the file updated with search points.
