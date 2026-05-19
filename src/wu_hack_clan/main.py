import threading
import control.controller as ctrl
import positioning.sensors as sensors
from queue import Queue


def main():
    q = Queue()

    t1 = threading.Thread(target=ctrl.main, args=(q,))
    t2 = threading.Thread(target=sensors.GNSS().main, args=(q,))

    t1.start()
    t2.start()