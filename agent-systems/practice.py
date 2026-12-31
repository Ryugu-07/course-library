"""Run one learner test. Use reference helpers from other chapters."""
import argparse
import os
import unittest

parser = argparse.ArgumentParser()
parser.add_argument("number", type=int, choices=range(1, 21))
n = parser.parse_args().number
os.environ["STUDENT"] = "1"
import mini201
import student201
import test_mini201

if n == 18:
    # A learner can go straight to fault injection without implementing lab 05.
    student201.deliver = mini201.deliver
name = f"test_{n:02}"
print(f"Agent 201 · student201.py · LAB {n:02}", flush=True)
result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([test_mini201.Lab(name)]))
raise SystemExit(0 if result.wasSuccessful() else 1)
