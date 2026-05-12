import math
import random

class GridSimulator:
    def __init__(self):
        self.hour = 8.0  # Start at 8 AM
        self.time_step = 0.5  # 30 mins per tick

    def get_solar_production(self):
        # Peak at 12:00 PM (12.0), zero before 6 AM and after 6 PM
        if 6 <= self.hour <= 18:
            # Use a sine wave to simulate sun movement
            # Peak power of 8.0 kW
            peak_power = 8.0
            return peak_power * math.sin(math.pi * (self.hour - 6) / 12)
        return 0.0

    def get_market_price(self):
        # Higher prices during morning (8-10) and evening (17-21) peaks
        if (8 <= self.hour <= 10) or (17 <= self.hour <= 21):
            return round(random.uniform(0.60, 0.90), 2)
        return round(random.uniform(0.15, 0.35), 2)

    def get_household_load(self):
        # Baseline load + spikes when people are home
        baseline = 1.5
        if (7 <= self.hour <= 9) or (18 <= self.hour <= 22):
            return baseline + random.uniform(2.0, 4.0)
        return baseline + random.uniform(0.0, 1.0)

    def step(self):
        # Advance time by the time_step and wrap around 24 hours
        self.hour = (self.hour + self.time_step) % 24