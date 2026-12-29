"""Contractors Yard: two-storey stone farmhouse with a long single-storey extension of glazed arches.
Same axes as plan.py: x along the front, z towards the front. L W EAVES are the farmhouse's while it is built."""
TH, PT, PITCH, CEIL, HCEIL, SILL, HEAD, FLOOR = .30, .12, 35.0, 3.00, 2.70, .85, 2.20, .010
OLD = (-9.44, -2.94); HW, HEAVES = 4.0, 5.00                 # farmhouse: ends, half depth, eaves
EXT = dict(x0=-2.94, x1=9.20, W=3.5, eaves=3.10)            # extension
L, W, EAVES = 9.44, HW, HEAVES; XI, ZI = 9.14, 3.7
DX = -6.19; DOOR = (DX - .55, DX + .55); GF = (.85, 2.15); UF = (3.45, 4.60)
w_ = lambda c, h=.55: (c - h, c + h)
OUTSIDE = {"front": [(*w_(DX - 1.95), *GF, "small"), (*DOOR, 0, 2.15, "plank"), (*w_(DX + 1.95), *GF, "small")],
 "back": [(-8.2, -7.1, *GF, "small"), (-5.0, -3.94, 0, 2.15, "plank")], "left": [(-2.2, -1.3, 1.30, 2.15, "small")], "right": [(1.4, 2.46, 0, 2.15, "plank")]}
UPPER = {"front": [(a, b, *UF) for a, b, *_ in OUTSIDE["front"]], "back": [(a, b, *UF) for a, b, *_ in OUTSIDE["back"]], "left": [(-2.2, -1.3, *UF)], "right": []}
ARCHES = [3.13 + (i - 2) * 2.35 for i in range(5)]; AH = .85
EXTWIN = {"back": [(-2.2, -1.0, .85, 2.30), (.65, 1.85, .85, 2.30), (5.9, 8.1, .85, 2.30)], "right": [(.75, 2.75, .10, 2.60)]}
INHOUSE = [("x", .7, -9.14, -3.24, "solid", [(-4.9, -3.84)]), ("z", -7.03, 1.78, 3.7, "solid", [(1.9, 2.96)]), ("x", 1.72, -9.14, -6.97, "solid", []), ("z", -5.68, -3.7, .64, "solid", [(-1.0, .06)])]
INEXT = [("z", 4.30, -3.2, 3.2, "solid", [(-2.4, -1.34)])]
INSIDE = INHOUSE + INEXT
ROOMS = [("Main office", -2.94, 4.24, -3.2, 3.2, 1), ("Manager's office", 4.36, 8.90, -3.2, 3.2, 0), ("Hall", -6.97, -3.24, .76, 3.7, 0), ("Toilet", -9.14, -7.09, 1.78, 3.7, 0),
 ("Kitchen", -9.14, -5.74, -3.7, .64, 0), ("Boot room", -5.62, -3.24, -3.7, .64, 0)]
STAIR = dict(x0=-4.95, x1=-8.20, z0=.78, z1=1.64, n=14, top=3.0)   # rises to the left from the hall, landing at the end wall
UPROOM = ("Games room", -9.14, -3.24, -3.7, 3.7)
UPFURN = [("poolTable", -6.2, -1.45, 0), ("cueStand", -3.50, -3.2, -90), ("wallTv", -6.05, -3.70, 0), ("sofaThree", -5.6, 3.15, 180), ("coffeeTable", -3.95, 3.08, 90), ("plant", -8.75, 3.35, 0)]
HEARTH = dict(x=-2.20, wall=-2.94, half=1.06, open=.88, head=1.75)
FURN = [("logBurner", -2.48, 0, 90), ("sofaTwo", 1.0, 0, -90), ("coffeeTable", -.45, 0, 90), ("financeDesk", .35, 2.12, 90), ("officeChair", 1.25, 2.12, -90),
 ("computerDesk", -1.60, -2.74, 0), ("officeChair", -1.60, -1.78, 180), ("computerDesk", 1.25, -2.74, 0), ("officeChair", 1.25, -1.78, 180),
 ("jobBoard", 4.24, .2, -90), ("trophies", 4.0, 1.7, -90), ("plant", 3.9, 2.9, 0),
 ("computerDesk", 7.0, 1.75, 90), ("officeChair", 7.95, 1.75, -90), ("meetingChair", 5.9, 1.3, 90), ("meetingChair", 5.9, 2.2, 90), ("bookcase", 4.58, 1.0, 90), ("plant", 4.72, 2.85, 0),
 ("diningTable", 7.0, -2.05, 0), *[("diningChair", 7.0 + a, -2.55, 0) for a in (-.32, .32)], *[("diningChair", 7.0 + a, -1.55, 180) for a in (-.32, .32)], ("wallTv", 8.90, -1.1, -90),
 ("fridgeCream", -8.84, .28, 90), ("kitchenDrawers", -8.82, -.52, 90), ("butlerSink", -8.82, -1.43, 90), ("rangeCooker", -8.83, -2.45, 90),
 ("diningTable", -6.75, -2.0, 90), *[("diningChair", -7.25, -2.0 + a, 90) for a in (-.32, .32)], *[("diningChair", -6.25, -2.0 + a, -90) for a in (-.32, .32)], ("noticeboard", -5.74, -1.9, -90),
 ("lockers", -3.51, -1.4, -90), ("coatStand", -5.38, -2.0, 90), ("toiletPan", -8.80, 3.35, 90), ("washbasin", -8.86, 2.4, 90),
 ("plant", -3.6, 3.3, 0)]
