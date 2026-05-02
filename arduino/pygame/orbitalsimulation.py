from skyfield.api import load

ts = load.timescale()
t = ts.now()
# Your location
planet = load('de421.bsp')
earth,mars = planet['earth'],planet['moon']
position = earth.at(t).observe(mars)
altitude, azimuth, distance = position.apparent().altaz()
print(f"Altitude: {altitude.degrees:.2f}°")    
print(f"Azimuth:  {azimuth.degrees:.2f}°")