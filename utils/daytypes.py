from enum import Enum
from .time import Time
from .shift import Shift

class DayOperation(Enum):
    ADD = 1
    REMOVE = 2

class Day:
    day: str

    def get_operation(self) -> DayOperation:
        return DayOperation.ADD

    def get_start(self) -> str:
        """Get the start time of the shift as a string."""
        return "00:00"

    def get_end(self) -> str:
        """Get the end time of the shift as a string."""
        return "00:00"

    def get_break_in_mins(self) -> str:
        """Get the length of the lunchbreak as an integer."""
        return '0'

    def get_notes(self) -> str:
        """Get the notes for the shift."""
        return ""

class Workday(Day):
    shifts: list[Shift]

    def __init__(self, day: str, shifts: list[Shift]) -> None:
        self.day = day
        self.shifts = shifts

    def get_start(self) -> str:
        return str(self.shifts[0].start)
    
    def get_end(self) -> str:
        end_of_workday: Time = Time(self.get_start())

        for shift in self.shifts:
            shift_length: Time = Time.diff(shift.start, shift.end)
            end_of_workday.add(hours=shift_length.hour, minutes=shift_length.minute)

        return str(end_of_workday)

    def get_break_in_mins(self) -> str:
        breaks: int = 0

        for shift in self.shifts:
            shift_length: Time = Time.diff(shift.start, shift.end)
            
            if shift_length.hour >= 9:
                breaks += 30
            elif shift_length.hour >= 7:
                breaks += 20

        return str(breaks)
    
    def get_notes(self) -> str:
        if len(self.shifts) == 1:
            return ""
        
        return ' és '.join([f'{shift.start}-{shift.end}' for shift in self.shifts])

class Restday(Day):
    def __init__(self, day: str) -> None:
        self.day = day

    def get_operation(self) -> DayOperation:
        return DayOperation.REMOVE

class Sickday(Day):
    cancelled_shifts: list[Shift] # the hours the student would've worked

    def __init__(self, day: str, shifts: list[Shift]) -> None:
        self.day = day
        self.cancelled_shifts = shifts

class DayTypes(Enum):
    WORKDAY = 1
    RESTDAY = 2
    SICKDAY = 3

#factory method
def create_day(type: DayTypes, day: str, shifts: list[Shift] | None) -> Day:
    match type:
        case DayTypes.WORKDAY:
            if shifts is None:
                raise ValueError("Shifts cannot be None during a Workday!")
            
            return Workday(day, shifts)
        
        case DayTypes.RESTDAY:
            return Restday(day)
        
        case DayTypes.SICKDAY:
            if shifts is None:
                raise ValueError("Shifts cannot be None during a Sickday!")
            
            return Sickday(day, shifts)