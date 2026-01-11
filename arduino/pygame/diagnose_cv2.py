import numpy as np
import math 
import heapq
import random
# Your agent
def calculate_repulsive_force(x, y, ox1, oy1,angle = None):
    agent_pos = np.array([x, y])
    obstacles = [
        np.array([ox1, oy1]),
    ]


    # Calculate forces
    total_force = np.array([0.0, 0.0])

    # Repulsive from obstacles
    for obs in obstacles:
        diff = agent_pos - obs
        dist = np.linalg.norm(diff)
        if dist > 0.1:
            force = (1000 / dist**2) * (diff / dist)
            total_force += force
        repulsedvecx = total_force[0]*math.cos(math.radians(angle))
        repulsedvecy = total_force[1]*math.sin(math.radians(angle))
    return repulsedvecx, repulsedvecy
