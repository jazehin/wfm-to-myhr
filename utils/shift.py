from .time import Time

class Shift:
    start: Time
    end: Time

    def __init__(self, start: str, end: str) -> None:
        self.start = Time(start)
        self.end = Time(end)

        if Time.diff(self.start, self.end).hour < 3:
            raise ValueError("Shift cannot be shorter than 3 hours!")
        
    def __str__(self) -> str:
        return f'{self.start} - {self.end}'

    def get_length(self) -> Time:
        return Time.diff(self.start, self.end)