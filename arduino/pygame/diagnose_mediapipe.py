import importlib, sys, traceback, struct

print('Running mediapipe diagnostic')
try:
    mp = importlib.import_module('mediapipe')
    print('OK mediapipe', getattr(mp, '__version__', None))
    print('mediapipe file:', getattr(mp, '__file__', None))
except Exception:
    traceback.print_exc()

print('---')
print('sys.executable:', sys.executable)
print('Python version:', sys.version.replace('\n', ' '))
print('Python bits:', struct.calcsize('P')*8)
print('sys.path:')
print('\n'.join(sys.path))
