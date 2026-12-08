import math

#this function assigns each fieldwork point to a boundary point
def assign_points(boundary, points, tolerance = 25.0):
    boundary = boundary[:-1]                      # drop the repeated closing row
    fieldList = []
    boundaryList = []

    for p in range(len(points)):
        name, north, east = points[0][p], points[1][p], points[2][p]

        # check the distance from this point to every corner, remember the closest
        best = None
        dist = 999999

        for b in range(len(boundary)):
            d = math.hypot(north - boundary["northing"][b], east - boundary["easting"][b])
            if d < dist:
                dist = d
                best = b
        if dist > tolerance:
            continue                          # too far from every corner, skip it

        fieldList.append((name, north, east))
        boundaryList.append((best, boundary["northing"][best], boundary["easting"][best]))

    return fieldList, boundaryList
