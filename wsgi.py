"""Entry point for a private HTTPS pilot behind a reverse proxy."""

import os

os.environ.setdefault("RIDE_DEMO", "0")
from student_teacher_driver.ride import init, DEMO

if DEMO:
    raise RuntimeError("Do not expose sample accounts on a network.")
init()
from server import app as application
