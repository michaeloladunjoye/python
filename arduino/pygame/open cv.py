import heapq
import math

def astar(graph, start, goal, heuristic):
    """Basic A* pathfinding - finds shortest path"""
    
    # Open set: nodes to explore (priority queue)
    open_set = [(0, start)]
    
    # Track path: came_from[node] = previous_node
    came_from = {}
    
    # Cost from start: g_score[node] = steps from start
    g_score = {start: 0}
    
    # Total cost: f_score[node] = g + h
    f_score = {start: heuristic(start, goal)}
    
    # Main loop
    while open_set:
        current_f, current = heapq.heappop(open_set)
        
        # Found goal?
        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return path
        
        # Check neighbors
        if current not in graph:
            continue
            
        for neighbor in graph[current]:
            # G-cost is simply +1 for each step (unweighted graph)
            new_cost = g_score[current] + 1
            
            # Better path found?
            if neighbor not in g_score or new_cost < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = new_cost
                f_score[neighbor] = new_cost + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
    
    return None  # No path


# Simple grid graph
graph = {
    'A': ['B', 'D'],
    'B': ['A', 'C', 'E'],
    'C': ['B', 'F'],
    'D': ['A', 'E', 'G'],
    'E': ['B', 'D', 'F', 'H'],
    'F': ['C', 'E', 'I'],
    'G': ['D', 'H'],
    'H': ['E', 'G', 'I'],
    'I': ['F', 'H']
}

# Node positions (these could be GPS coordinates)
positions = {
    'A': (50.7967, -1.0918), 'B': (50.7970, -1.0900), 'C': (50.7973, -1.0882),
    'D': (50.7950, -1.0918), 'E': (50.7953, -1.0900), 'F': (50.7956, -1.0882),
    'G': (50.7933, -1.0918), 'H': (50.7936, -1.0900), 'I': (50.7939, -1.0882)
}

def heuristic(node, goal):
    """Heuristic: GPS distance between two nodes"""
    return gps_distance(node, goal)


def gps_distance(node, goal):
    """
    Calculate distance between two GPS coordinates using Haversine formula
    
    Args:
        node: First node ID
        goal: Second node ID
    
    Returns:
        Distance in meters
    """
    # Get GPS coordinates from positions
    lat1, lon1 = positions[node]
    lat2, lon2 = positions[goal]
    
    # Earth radius in meters
    R = 6371000
    
    # Convert degrees to radians
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    # Haversine formula
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    distance = R * c
    return distance


def travel_time(node, goal, speed_mps=13.89):
    distance = gps_distance(node, goal)
    time = distance / speed_mps
    return time


# Run A*
print("A* Pathfinding with GPS Coordinates")
print("-" * 50)

path = astar(graph, 'A', 'F', heuristic)

if path:
    print(f"\nPath found: {' → '.join(path)}")
    print(f"Number of waypoints: {len(path)}")
    print(f"Number of steps: {len(path) - 1}")
    
    # Calculate total distance and time
    total_distance = 0
    total_time = 0
    
    print("\nSegment details:")
    for i in range(len(path) - 1):
        current_node = path[i]
        next_node = path[i + 1]
        
        dist = gps_distance(current_node, next_node)
        time = travel_time(current_node, next_node)
        
        total_distance += dist
        total_time += time
        
        print(f"  {current_node} → {next_node}: {dist:.2f}m ({time:.2f}s)")
    
    lat2, lon2 = positions[path[1]]
    lat1, lon1 = positions[path[0]]
    dlon = lon2 - lon1
    x = math.cos(lat2) * math.sin(dlon)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)    
    bearing_rad = math.atan2(x, y)
    bearing_deg = (math.degrees(bearing_rad) + 360) % 360
    print(f"\nTotal distance: {total_distance:.2f} meters ({total_distance/1000:.3f} km)")
    print(f"Total time: {total_time:.2f} seconds ({total_time/60:.2f} minutes)")
    
else:
    print("\nNo path found!")