from dataclasses import dataclass

@dataclass
class Coordinate:
    x: float
    y: float

class Program:
    # Includes coordinates of where the trucks should travel to (Coordinates marked in the program)
    coordinates = [Coordinate(x=0, y=0), Coordinate(x=1, y=1), Coordinate(x=2, y=2)] # Example list of coordinates, should be filled with actual coordinates from the program
class Pathing:
    # Based on current position and coordinates in the program, calculates a point along the path to travel towards
    
    pass
