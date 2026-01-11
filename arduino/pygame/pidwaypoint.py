import numpy as np
from scipy.linalg import cholesky

class UnscentedKalmanFilter:
    def __init__(self, state_dim, measurement_dim, process_noise, measurement_noise):
        """
        Initialize UKF
        
        Args:
            state_dim: Dimension of state vector
            measurement_dim: Dimension of measurement vector
            process_noise: Process noise covariance (Q)
            measurement_noise: Measurement noise covariance (R)
        """
        self.nx = state_dim
        self.nz = measurement_dim
        
        # State estimate and covariance
        self.x = np.zeros(state_dim)
        self.P = np.eye(state_dim)
        
        # Noise covariances
        self.Q = process_noise
        self.R = measurement_noise
        
        # UKF parameters
        self.alpha = 1e-3  # Spread of sigma points
        self.beta = 2.0    # Distribution info (2 for Gaussian)
        self.kappa = 0.0   # Secondary scaling parameter
        
        # Compute lambda and weights
        self.lambda_ = self.alpha**2 * (self.nx + self.kappa) - self.nx
        self._compute_weights()
    
    def _compute_weights(self):
        """Compute weights for sigma points"""
        self.Wm = np.zeros(2 * self.nx + 1)  # Weights for mean
        self.Wc = np.zeros(2 * self.nx + 1)  # Weights for covariance
        
        self.Wm[0] = self.lambda_ / (self.nx + self.lambda_)
        self.Wc[0] = self.lambda_ / (self.nx + self.lambda_) + (1 - self.alpha**2 + self.beta)
        
        for i in range(1, 2 * self.nx + 1):
            self.Wm[i] = 1 / (2 * (self.nx + self.lambda_))
            self.Wc[i] = 1 / (2 * (self.nx + self.lambda_))
    
    def _generate_sigma_points(self, x, P):
        """Generate sigma points from mean and covariance"""
        sigma = np.zeros((2 * self.nx + 1, self.nx))
        sigma[0] = x
        
        try:
            L = cholesky((self.nx + self.lambda_) * P, lower=True)
        except np.linalg.LinAlgError:
            L = cholesky((self.nx + self.lambda_) * P + np.eye(self.nx) * 1e-6, lower=True)
        
        for i in range(self.nx):
            sigma[i + 1] = x + L[:, i]
            sigma[self.nx + i + 1] = x - L[:, i]
        
        return sigma
    
    def _state_transition(self, x, dt):
        """
        State transition function: x_new = f(x, dt)
        Modify this for your specific system model
        """
        return x.copy()
    
    def _measurement_function(self, x):
        """
        Measurement function: z = h(x)
        Modify this for your specific measurement model
        """
        # Measure all 3 positions
        # z = [pos_x, pos_y, pos_z]
        return x
    
    def predict(self, dt):
        """Predict step"""
        # Generate sigma points
        sigma = self._generate_sigma_points(self.x, self.P)
        
        # Propagate sigma points through state transition
        sigma_pred = np.zeros_like(sigma)
        for i in range(2 * self.nx + 1):
            sigma_pred[i] = self._state_transition(sigma[i], dt)
        
        # Compute predicted mean
        self.x = np.sum(self.Wm[:, np.newaxis] * sigma_pred, axis=0)
        
        # Compute predicted covariance
        self.P = self.Q.copy()
        for i in range(2 * self.nx + 1):
            diff = sigma_pred[i] - self.x
            self.P += self.Wc[i] * np.outer(diff, diff)
    
    def update(self, z):
        """Update step with measurement z"""
        sigma = self._generate_sigma_points(self.x, self.P)
        z_sigma = np.zeros((2 * self.nx + 1, self.nz))
        for i in range(2 * self.nx + 1):
            z_sigma[i] = self._measurement_function(sigma[i])
        z_pred = np.sum(self.Wm[:, np.newaxis] * z_sigma, axis=0)
        Pzz = self.R.copy()
        for i in range(2 * self.nx + 1):
            diff = z_sigma[i] - z_pred
            Pzz += self.Wc[i] * np.outer(diff, diff)
        
        # Compute cross covariance
        Pxz = np.zeros((self.nx, self.nz))
        for i in range(2 * self.nx + 1):
            dx = sigma[i] - self.x
            dz = z_sigma[i] - z_pred
            Pxz += self.Wc[i] * np.outer(dx, dz)
        
        # Compute Kalman gain
        K = Pxz @ np.linalg.inv(Pzz)
        
        # Update state and covariance
        self.x += K @ (z - z_pred)
        self.P -= K @ Pzz @ K.T
    
    def get_state(self):
        """Return current state estimate"""
        return self.x
    
    def set_state(self, x, P=None):
        """Set state and optionally covariance"""
        self.x = x.copy()
        if P is not None:
            self.P = P.copy()

def pitch_yaw_to_direction(pitch, yaw,speed):
    dx = speed*np.sin(yaw) * np.cos(pitch)
    dy = speed*np.cos(yaw) * np.cos(pitch)
    dz = speed*np.sin(pitch)

    return np.array([dx, dy, dz])

# Example usage
if __name__ == "__main__":
    # System dimensions
    state_dim = 3  # [x, y, z]
    meas_dim = 3   # [x, y, z]
    pitch = float(input("Enter pitch value: ") )
    yaw = float(input("Enter yaw value: ") )
    speed = float(input("Enter speed value: "))
    update_rate = float(input("Enter update ratefor predition step: "))
    direction = pitch_yaw_to_direction(np.radians(pitch), np.radians(yaw), speed)
    Q = np.eye(state_dim) * 0.05
    R = np.eye(meas_dim) * 0.05
    ukf = UnscentedKalmanFilter(state_dim, meas_dim, Q, R)
    ukf.set_state(np.array([0, 0, 0]))
    dt =0.1
    updated_positions = np.array([direction[0] + 5, direction[1] + 5, direction[2] + 5])
    updated_positions = updated_positions + speed * dt  
    ukf.predict(direction)
    true_state = ukf.get_state()
    print(f" {len(updated_positions)}")
    ukf.update(updated_positions)
    
    print(f" State = {ukf.get_state()}")