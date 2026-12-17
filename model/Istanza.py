from dataclasses import dataclass

@dataclass
class Istanza():
    id: int
    factory: int
    ptimes: list
    due_dates: list
    tardiness: int
    jobs_per_factory: int
    jobs_order: list
    sequences: list

    def __str__(self):
        return f"{self.id} : {self.tardiness} \n {self.factory} \n {self.ptimes} \n {self.due_dates} "
