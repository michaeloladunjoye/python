from tkinter.tix import Control
import numpy as np
from scipy.optimize import minimize
import math
class MPC:
    """Compact Model Predictive Control"""
    
    def __init__(self, horizon=10, dt=0.1):
        self.horizon = horizon
        self.dt = dt
        self.n_states = 3    # [x, y, z]
        self.n_controls = 2  # [pitch, yaw]
        
        # Weights
        self.Q = np.diag([10, 10, 10])  # State cost
        self.R = np.diag([0.3,0.3])      # Control cost
        
        # Constraints
        self.u_min = np.array([-5.0, -5.0])
        self.u_max = np.array([5.0, 5.0])
    
    def dynamics(self, state, control):
        """Predict next state with kinematic equations"""
        x, y, z = state
        pitch, yaw = control
        
        pitch_rad = pitch
        yaw_rad = yaw
        dt = self.dt
        
        # Velocity from pitch and yaw angles
        dx = np.cos(pitch_rad) * np.cos(yaw_rad)
        dy = np.cos(pitch_rad) * np.sin(yaw_rad)
        dz = np.sin(pitch_rad)
        
        return np.array([
         dx,dy,dz
        ])
    
    def predict(self, state, controls):
        """Predict trajectory"""
        traj = np.zeros((self.horizon + 1, self.n_states))
        traj[0] = state
        for k in range(self.horizon):
            traj[k + 1] = self.dynamics(traj[k], controls[k])
        return traj
    
    def cost(self, u_flat, state, ref):
        """Calculate cost"""
        u = u_flat.reshape(self.horizon, self.n_controls)
        traj = self.predict(state, u)
        
        total = 0
        for k in range(self.horizon):
            err = traj[k] - ref[k]
            total += err.T @ self.Q @ err + u[k].T @ self.R @ u[k]
        return total
    
    def control(self, state, reference):
        """Compute optimal control"""
        u0 = np.zeros(self.horizon * self.n_controls)
        bounds = [(self.u_min[i % self.n_controls], 
                   self.u_max[i % self.n_controls]) 
                  for i in range(len(u0))]
        
        result = minimize(self.cost, u0, args=(state, reference),
                         method='SLSQP', bounds=bounds,
                         options={'maxiter': 100, 'disp': False})
        
        return result.x.reshape(self.horizon, self.n_controls)[0]



def check_controls_vs_position(controls, final_pos, target_pos):
    """
    Analyze how pitch/yaw controls affected the final position.
    
    Args:
        controls: list of [pitch, yaw] control inputs
        final_pos: array [x, y, z] - final position reached
        target_pos: array [x, y, z] - target position
    
    Returns:
        dict with control analysis
    """
    controls = np.array(controls)
    final_pos = np.array(final_pos)
    target_pos = np.array(target_pos)
    
    # Average controls
    avg_pitch = np.mean(controls[:, 0])
    avg_yaw = np.mean(controls[:, 1])
    
    # Min/Max controls
    min_pitch = np.min(controls[:, 0])
    max_pitch = np.max(controls[:, 0])
    min_yaw = np.min(controls[:, 1])
    max_yaw = np.max(controls[:, 1])
    
    # Position error
    pos_error = final_pos - target_pos
    total_error = np.linalg.norm(pos_error)
    
    # Expected direction (from pitch/yaw)
    pitch_rad = avg_pitch * np.pi / 180
    yaw_rad = avg_yaw * np.pi / 180
    expected_vx = np.cos(pitch_rad) * np.cos(yaw_rad)
    expected_vy = np.cos(pitch_rad) * np.sin(yaw_rad)
    expected_vz = np.sin(pitch_rad)
    
    return {
        'avg_pitch': avg_pitch,
        'avg_yaw': avg_yaw,
        'min_pitch': min_pitch,
        'max_pitch': max_pitch,
        'min_yaw': min_yaw,
        'max_yaw': max_yaw,
        'position_error': pos_error,
        'total_error': total_error,
        'expected_direction': [expected_vx, expected_vy, expected_vz],
        'final_pos': final_pos,
        'target_pos': target_pos
    }


# ==============================================================
# EXAMPLE USAGE
# ==============================================================

def example():
    """Simple point-to-point example"""
    mpc = MPC(horizon=15, dt=0.1)
    
    state = np.array([0.0, 0.0, 0.0])
    target = np.array([0.86, 0.36, 0.39])
    
    states = [state.copy()]
    Control = []
    for step in range(80):
        # Reference = target for all horizon steps
        ref = np.tile(target, (mpc.horizon, 1))
        
        # Get control
        u = mpc.control(state, ref)
        # Apply control
        Control.append(u)
        state= mpc.dynamics(state, u)
        states.append(state.copy())
        if step % 20 == 0:
            dist = np.linalg.norm(state[:2] - target[:2])
            print(f"Step {step}: pos=({state[0]:.2f},{state[1]:.2f},{state[2]:.2f}), dist={dist:.2f}")
        if step == 60:
            print("Final position reached.")
            print(f"Final pos=({state[0]:.2f},{state[1]:.2f},{state[2]:.2f})")
            print("Control inputs:",Control[0],Control[1])
    
    # Check accuracy
    # Analyze controls vs final position
    control_analysis = check_controls_vs_position(Control, state, target)
    print("\n=== Control Analysis ===")
    print(f"Average Pitch: {control_analysis['avg_pitch']:.4f}°")
    print(f"Average Yaw: {control_analysis['avg_yaw']:.4f}°")
    print(f"Pitch Range: [{control_analysis['min_pitch']:.4f}, {control_analysis['max_pitch']:.4f}]°")
    print(f"Yaw Range: [{control_analysis['min_yaw']:.4f}, {control_analysis['max_yaw']:.4f}]°")
    print(f"Expected Direction (from avg pitch/yaw): {control_analysis['expected_direction']}")
    print(f"Final Position Error: {control_analysis['position_error']}")
    
    states = np.array(states)
    import matplotlib.pyplot as plt
    plt.figure(figsize=(8, 6))
    plt.plot(states[:, 0], states[:, 1], 'b-', linewidth=2, label='Path')
    plt.plot(0, 0, 'go', markersize=10, label='Start')
    plt.plot(target[0], target[1], 'r*', markersize=15, label='Target')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.title('MPC Trajectory')
    plt.legend()
    plt.grid(True)
    plt.axis('equal')
    plt.show()

if __name__ == "__main__":
    example()
    