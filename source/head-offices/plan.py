"""Contractors Yard: head office, the one set of numbers behind every picture and drawing.
Metres. x runs along the front, z towards the front, 0 0 is the middle of the building."""
BAY, L, W, TH, PT = 6.0, 12.0, 6.0, .30, .12          # bay, half length, half depth, outside wall, inside wall
EAVES, PITCH, CEIL, SILL, HEAD, FLOOR = 3.60, 12.5, 3.00, .85, 2.30, .010
XI, ZI = L - TH, W - TH
PORCH = dict(x=-3.0, half=3.0, deep=2.4, pitch=20)
WIN = (SILL, HEAD, "win"); HIGH = (1.55, HEAD, "win")
OUTSIDE = {  # openings: start, end, sill, head, kind
 "front": [(-10.8, -7.2, *WIN), (-4.8, -4.16, .10, 2.40, "win"), (-4.1, -1.9, 0, 2.40, "double"), (-1.84, -1.2, .10, 2.40, "win"), (1.2, 4.8, *WIN), (7.2, 10.8, *WIN)],
 "back": [(-10.2, -7.8, *HIGH), (-4.9, -4.1, *HIGH), (-1.9, -1.1, *HIGH), (.5, 1.56, 0, 2.40, "steel"), (2.4, 4.8, *WIN), (7.2, 10.8, *WIN)],
 "left": [(-3.53, -2.47, 0, 2.40, "steel"), (1.2, 4.8, *WIN)],
 "right": [(-4.8, -1.2, *WIN), (1.2, 4.8, *WIN)]}
INSIDE = [  # along, where, from, to, kind, doors (start, end)
 ("z", -6, -ZI, ZI, "solid", [(-1.36, -.30), (.50, 1.56)]), ("x", 0, -XI, -6.06, "solid", [(-7.85, -6.79)]),
 ("x", 0, -5.94, -.06, "solid", [(-2.10, -1.04)]), ("x", -1.66, -5.94, -.06, "solid", [(-4.98, -3.92), (-2.84, -1.78)]),
 ("z", -3, -ZI, -1.72, "solid", []),
 ("z", 0, -ZI, .06, "solid", [(-1.36, -.30)]), ("z", 0, .06, ZI, "glass", [(.60, 1.66)]),
 ("z", 6, -ZI, ZI, "glass", [(-1.66, -.60), (.60, 1.66)]), ("x", 0, 6.06, XI, "solid", [])]
ROOMS = [  # name, x0, x1, z0, z1, open to the roof
 ("Staff canteen", -XI, -6.06, .06, ZI, 0), ("Boot and changing room", -XI, -6.06, -ZI, -.06, 0), ("Reception", -5.94, -.06, .06, ZI, 1),
 ("Passage", -5.94, -.06, -1.60, -.06, 0), ("Toilet", -5.94, -3.06, -ZI, -1.72, 0), ("Toilet", -2.94, -.06, -ZI, -1.72, 0),
 ("Operations office", .06, 5.94, -ZI, ZI, 1), ("Boardroom", 6.06, XI, .06, ZI, 0), ("Manager's office", 6.06, XI, -ZI, -.06, 0)]
FURN = [("trophies", -3.2, .32, 0), ("sofaThree", -5.42, 3.55, 90), ("coffeeTable", -4.10, 3.55, 90), ("financeDesk", -1.50, 3.6, 90), ("officeChair", -.62, 3.6, -90), ("plant", -5.5, 5.3, 0), ("plant", -.45, 5.3, 0),
 ("computerDesk", 3, 4.07, 0), ("officeChair", 3, 5.02, 180), ("computerDesk", 3, 3.13, 180), ("officeChair", 3, 2.18, 0), ("computerDesk", 3.2, -2.93, 0), ("officeChair", 3.2, -1.98, 180), ("computerDesk", 3.2, -3.87, 180), ("officeChair", 3.2, -4.82, 0),
 ("jobBoard", .06, -3.6, 90), ("keyCabinet", .06, -2.25, 90), ("printer", 5.6, -5.2, -90), ("waterCooler", 5.7, -4.3, -90), ("plant", 5.55, 5.3, 0), ("plant", .45, 5.3, 0),
 ("tableBoardroomSet", 9.1, 3.0, 0), *[("meetingChair", x, 1.77, 0) for x in (7.9, 9.1, 10.3)], *[("meetingChair", x, 4.23, 180) for x in (7.9, 9.1, 10.3)], ("wallTv", 9.1, .06, 0), ("coffeeStation", 11.1, .40, 0), ("plant", 11.3, 5.3, 0),
 ("computerDesk", 9.7, -3.3, 90), ("officeChair", 10.65, -3.3, -90), ("meetingChair", 8.6, -2.8, 90), ("meetingChair", 8.6, -3.8, 90), ("sofaTwo", 9.2, -.58, 180), ("bookcase", 11.0, -.32, 180), ("plant", 6.5, -5.3, 0),
 ("fridgeCream", -11.3, .40, 0), ("kitchenDrawers", -10.45, .40, 0), ("butlerSink", -9.52, .40, 0), ("rangeCooker", -8.5, .40, 0), *[q for t in (-10.2, -8.0) for q in (("diningTable", t, 3.4, 0), *[("diningChair", t + a, 3.4 - .5, 0) for a in (-.32, .32)], *[("diningChair", t + a, 3.4 + .5, 180) for a in (-.32, .32)])], ("noticeboard", -6.06, 3.4, -90),
 ("lockers", -10.8, -5.42, 0), ("lockers", -9.35, -5.42, 0), ("lockers", -7.9, -5.42, 0), ("butlerSink", -10.9, -.42, 180), ("coatStand", -9.6, -.42, 180), ("coatStand", -8.8, -.42, 180), ("firstAid", -6.06, -3, -90),
 ("toiletPan", -4.5, -5.35, 0), ("washbasin", -3.34, -3.9, -90), ("plant", -5.55, -5.3, 0), ("toiletPan", -1.5, -5.35, 0), ("washbasin", -.34, -3.9, -90), ("plant", -2.55, -5.3, 0)]
