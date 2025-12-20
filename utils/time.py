class Time:
    """Self-defined time class for dealing with shift times."""
    hour: int
    minute: int

    def __init__(self, time: str) -> None:
        """
        Constructor for the Time type.

        Accepts a string in \"HH:MM\" format.

        Handles overflowing values: \"34:00\" is saved as 10:00.

        Incorrect format results in a ValueError."""
        data = time.split(':')

        if len(data) != 2:
            raise ValueError("Invalid time format!")

        self.hour = int(data[0])
        self.minute = int(data[1]) 

        self.add() # to handle overflow values

    def __str__(self) -> str:
        return f'{self.hour:0>2d}:{self.minute:0>2d}'

    def add(self, hours: int = 0, minutes: int = 0) -> None:
        self.minute += minutes

        if self.minute >= 60:
            self.hour += 1
        self.hour += hours

        self.minute %= 60
        self.hour %= 24

    @staticmethod
    def diff(t1: 'Time', t2: 'Time') -> 'Time':
        """Get the difference between two Time objects in the Time format. 
        
        The first one must always be the lower value, eg. t1=Time('08:00') t2=Time('16:20') for a day shift or t1=Time('21:00') t2=Time('06:00') for a night shift.
        """
        if t1.hour > t2.hour:
            t2.hour += 24

        hour_diff: int = abs(t2.hour - t1.hour)
        min_diff: int = t2.minute - t1.minute

        if min_diff < 0:
            hour_diff -= 1

        return Time(f'{hour_diff}:{min_diff}')