import math
import pandas as pd
import requests
from shapely.geometry import Point, Polygon

# SETTINGS 
distance = 150          # How far (ft) around the center to look for parcels.
tolerance = 1.0         # Simplify tolerance (ft). Points closer than this to a straight line are dropped.

# Curves
gentle_turn_deg = 25    # a corner that turns less than this many degrees is "gentle"
short_edge_ft = 60      # and both sides of it are shorter than this many feet
max_gentle = 1          # more than this many gentle+short corners means a curve

URL = "https://services.nconemap.gov/secure/rest/services/NC1Map_Parcels/FeatureServer/1/query"


# This is the actual query and returns a list of parcels 
def ask_nc_onemap(easting, northing):
    parcelWanted = f"{easting},{northing}"
    params = {
        "geometry": parcelWanted,
        "geometryType": "esriGeometryPoint",
        "inSR": 2264,                          # NC State Plane, US feet
        "distance": distance,
        "units": "esriSRUnit_Foot",
        "outFields": "parno,siteadd,cntyname,gisacres",
        "outSR": 2264,
        "f": "json",
    }

    reply = requests.get(URL, params=params).json()
    if "error" in reply:
        raise SystemExit(f"NC OneMap returned an error: {reply['error']}")
    return reply.get("features", [])


# Given the list of nearby parcel polygons and the center of the located corners, find nearest parcel
def pick_the_lot(parcels, easting, northing):
    center = Point(easting, northing)
    goodParcels = []

    for p in parcels:
        #geometry is the field that holds the parcel polygons, and rings[0] references those outline points
        parcel = p["geometry"]["rings"][0] 

        #contains is a Shapely method that checks if the given polygon contains the center point
        if Polygon(parcel).contains(center):
            goodParcels.append(p)

    if len(goodParcels) == 1: return goodParcels[0]
    if not parcels:
        raise SystemExit("No parcels found near the center of your corners.\nThe lot may be missing or out of date.")
    print("Could not pick one lot. Nearby parcels:")
    for p in parcels:
        a = p["attributes"]
        print("  ", a["parno"], repr(a["siteadd"]), a["gisacres"], "ac")
    raise SystemExit("Check your found corners.")

# finds the number of conrers that are close to eachotehr with a slight angle (indicating a curve)
# returns gentle_count as an integer 
def count_gentle_corners(corners):
    gentle_count = 0
    for i, this_corner in enumerate(corners):
        previous_corner = corners[i - 1]
        next_corner = corners[(i + 1) % len(corners)]

        # the two line segment that meet at this corner, as east/north steps (feet)
        in_east = this_corner[0] - previous_corner[0]
        in_north = this_corner[1] - previous_corner[1]
        out_east = next_corner[0] - this_corner[0]
        out_north = next_corner[1] - this_corner[1]

        # how long each line segment is
        length_in = math.hypot(in_east, in_north)
        length_out = math.hypot(out_east, out_north)

        # which way each line segment points, in degrees (0 = east, 90 = north)
        direction_in = math.degrees(math.atan2(in_north, in_east))
        direction_out = math.degrees(math.atan2(out_north, out_east))

        # how much the line bends at this corner (0 to 180)
        turn = abs(direction_out - direction_in)
        if turn > 180:
            turn = 360 - turn

        if turn < gentle_turn_deg and length_in < short_edge_ft and length_out < short_edge_ft:
            gentle_count += 1
    return gentle_count


# MAIN FUNCTION  (Main.py calls this)
def build_boundary(found_points, csv_path):
    # Computes center of located points 
    N_c = found_points[1].mean()
    E_c = found_points[2].mean()
            
    # Query NC OneMap and pick the lot.
    parcels = ask_nc_onemap(E_c, N_c)
    lot = pick_the_lot(parcels, E_c, N_c)
    info = lot["attributes"]
    print("Found:", info["parno"], repr(info["siteadd"]), info["cntyname"], info["gisacres"], "ac")

    # Step 3: clean up the outline (drop points that sit on straight lines).
    raw_polygon = lot["geometry"]["rings"][0]           # list of (E, N)

    #Polygon is a Shapely class that makes a shape from a list of coordinates
    #simplify is a Shapely method that cuts any corners that are on a straight line (within 1ft tolerance)
    outline = Polygon(raw_polygon).simplify(tolerance)
    corners = list(outline.exterior.coords)[:-1]     # drop the repeated last point
    print(f"{len(raw_polygon) - 1} points in the outline -> {len(corners)} real corners")

    # Skip curved lots.
    #gentle is an integer representing the number of corners that turns slightly and are close to another corner
    gentle = count_gentle_corners(corners) #corners is the list of fetched corners after simplify

    #max_gentle = 1
    if gentle > max_gentle:
        raise SystemExit(f"Curved lot, skipped ({len(corners)} corners, \n{gentle} gentle short-edge corners). No file written.")

    # Save the file for the main script.
    # Format: point,easting,northing
    # have to close the polygon by adding another one of the first point
    closed = corners + [corners[0]]
    table = pd.DataFrame({
        "point": range(len(closed)),
        "easting": [round(e, 3) for e, n in closed],
        "northing": [round(n, 3) for e, n in closed],
    })
    table.to_csv(csv_path, index=False, float_format="%.3f") 
