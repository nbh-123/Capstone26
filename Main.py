from pathlib import Path
from Filter import filter_job
from Query import build_boundary
from Anchor import anchor_points
import pandas as pd

DATA = Path(__file__).parent / "Data"

#This function prints the job folders of current jobs and returns the users job choice
def choose_job():       
    joblist = []
    for item in DATA.iterdir():                             #iterates through DATA folder 
        if item.is_dir(): joblist.append(item.name)         #if folder: append to joblist
    joblist.sort()
    if len(joblist) == 0:
        return None

    for i, jobName in enumerate(joblist, start = 1):        #cycles thru and prints job titles
        print(f"{i}: {jobName}")
    choice = int(input(f"Choose job (1-{len(joblist)}): "))
    return joblist[choice - 1]

#This function makes a new job folder 
def new_job():
    address = input("Enter the address of your new job: ")
    address = address.replace("/", "-")                     #so that slashes don't change the directory
    jobFolder = DATA / address
    jobFolder.mkdir()                                       #mkdir = make directory

    print(f"Great. Your new {address} job file lives in the folder:  {jobFolder}")
    input(f"The next step is moving your fieldwork file into {jobFolder}, named fieldwork.csv. Press Enter to continue, and rerun the script after adding the file.")
    return

#This function makes search points given the name of a job. It calls
#filter_job and anchor_points to map the fieldwork file onto the existing boundary
def make_search_points(jobName):
    #1. filters fieldwork file
    fieldPoints = filter_job(jobName)
    if fieldPoints is None: return 

    #2. builds boundary with Query.py
    path = (DATA / jobName / "boundary_points.csv")
    if not path.exists():
        try:
            build_boundary(fieldPoints, path)
        except SystemExit as error:
            print(error)        
            return
        if not path.exists(): return
    boundary = pd.read_csv(path)  #saves the boundary as a pandas DataFrame 

    #3. anchors boundary to points
    searchList = anchor_points(boundary, fieldPoints, DATA / jobName / "result.png")

    if len(searchList) == 0:
        print("Every corner has a monument, so there are no search points.")
        return

    #4. adds the search points to a copy of the fieldwork file
    searchPoints = []
    for i, north, east in searchList:
        searchPoints.append([(999 + i), round(north, 3), round(east, 3), "", "SEARCH"])

    fieldFile = DATA / jobName / "fieldwork.csv"
    outFile = DATA / jobName / "fieldwork_with_search.csv" #output file path

    fieldwork = pd.read_csv(fieldFile, header=None)
    combined = pd.concat([fieldwork, pd.DataFrame(searchPoints)]) #adds the search points at the end of the fieldwork file
    combined.to_csv(outFile, index=False, header=False)
    print(f"Fieldwork with search points saved to {outFile}")
    input("Press Enter to continue")

#Main calls the other functions and handles user interaction
def main():
    print("Hi user, welcome to SPG, a software designed to help surveyors find property corners.")

    while True:
        print("\n  1) Start a new job")
        print("  2) Make search points for an existing job")
        print("  3) Quit")
        choice = input("Type 1, 2 or 3: ")

        if choice == "1": new_job()

        elif choice == "2":
            jobName = choose_job()
            if jobName is None:
                print("\nThere are no jobs yet, so let's start a new one.")
                new_job()
            else: 
                make_search_points(jobName)

        elif choice == "3":
            print("Goodbye.")
            break
        else: print("Please type 1, 2 or 3.")

main()
