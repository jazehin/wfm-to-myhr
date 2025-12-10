class Workday:
    day: str
    workhours: list[tuple[str, str]] # [('08:00', '11:00'), ('15:00', '19:00')]
    sick_leave: bool = False # TODO: sickdays

    def __init__(self, day: str, workhours: list[tuple[str, str]]) -> None:
        self.day = day
        self.workhours = workhours