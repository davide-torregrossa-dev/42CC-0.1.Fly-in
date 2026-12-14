from drone import Drone


class Link:
    def __init__(self, a, b, max_drones):
        self.a = a
        self.b = b
        self.max_drones = max_drones
        self.drones: list(Drone) = []

    def show(self):
        print(
            f"Link: {self.a.name} <-> {self.b.name} | drones: {self.get_drones_amt()}/{self.max_drones}"
        )

    def get_drones_amt(self):
        return len(self.drones)
