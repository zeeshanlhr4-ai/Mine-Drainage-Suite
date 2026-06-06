"""
Mine Hydraulics & Drainage Calculation Core
This module contains the engineering formulas for pump sizing, system evaluations,
pipe optimizations, and emergency mine dewatering calculations.
"""

def calculate_friction_head(flow_gpm: float, pipe_id_in: float, length_ft: float, c_factor: float = 100.0) -> float:
    """
    Calculates the friction head loss in a pipe using the Hazen-Williams formula.
    
    Formula from textbook/Excel:
    h_f = (0.2083 * (100 / C)^1.85 * (q^1.85 / d^4.8655)) * (L / 100)
    
    Parameters:
    -----------
    flow_gpm : float
        Flow rate (q) in gallons per minute (gpm).
    pipe_id_in : float
        Inside diameter of the pipe (d) in inches.
    length_ft : float
        Total equivalent length of the pipe (L) in feet.
    c_factor : float, optional
        Hazen-Williams pipe roughness coefficient (C). Default is 100.0.
        
    Returns:
    --------
    float
        Friction head loss (h_f) in feet of fluid.
    """
    if flow_gpm <= 0.0 or length_ft <= 0.0:
        return 0.0
        
    if pipe_id_in <= 0.0:
        raise ValueError("Pipe inside diameter must be greater than zero.")
        
    if c_factor <= 0.0:
        raise ValueError("Hazen-Williams roughness coefficient (C) must be greater than zero.")
        
    # Apply Hazen-Williams head loss equation
    h_f = (0.2083 * (100.0 / c_factor)**1.85 * (flow_gpm**1.85 / pipe_id_in**4.8655)) * (length_ft / 100.0)
    return h_f


def calculate_velocity(flow_gpm: float, pipe_id_in: float, is_suction: bool = False) -> tuple[float, bool, str]:
    """
    Calculates the average fluid velocity in a pipe and checks against safety limits.
    
    Standard velocity equation for circular pipes:
    v = (q * 0.4085) / d^2
    
    Safety guidelines:
    - Suction velocity limit: 8.0 fps (feet per second)
    - Discharge velocity limit: 15.0 fps (feet per second)
    
    Parameters:
    -----------
    flow_gpm : float
        Flow rate (q) in gallons per minute (gpm).
    pipe_id_in : float
        Inside diameter of the pipe (d) in inches.
    is_suction : bool, optional
        True if calculating suction side velocity, False for discharge side. Default is False.
        
    Returns:
    --------
    tuple(float, bool, str)
        - velocity_fps (float): Fluid velocity in feet per second.
        - warning_flag (bool): True if velocity exceeds standard safety limits.
        - warning_msg (str): Warning description or empty string.
    """
    if flow_gpm <= 0.0:
        return 0.0, False, ""
        
    if pipe_id_in <= 0.0:
        raise ValueError("Pipe inside diameter must be greater than zero.")
        
    # Velocity calculation (in fps)
    velocity_fps = (flow_gpm * 0.4085) / (pipe_id_in ** 2)
    
    warning_flag = False
    warning_msg = ""
    
    if is_suction:
        limit = 8.0
        if velocity_fps > limit:
            warning_flag = True
            warning_msg = f"Suction velocity ({velocity_fps:.2f} fps) exceeds recommended limit of {limit:.1f} fps to prevent cavitation."
    else:
        limit = 15.0
        if velocity_fps > limit:
            warning_flag = True
            warning_msg = f"Discharge velocity ({velocity_fps:.2f} fps) exceeds recommended limit of {limit:.1f} fps to limit excessive friction and water hammer risk."
            
    return velocity_fps, warning_flag, warning_msg


def calculate_velocity_head(velocity_fps: float, g: float = 32.2) -> float:
    """
    Calculates the velocity head (dynamic head) of the fluid.
    
    Formula:
    h_v = v^2 / (2 * g)
    
    Parameters:
    -----------
    velocity_fps : float
        Fluid velocity (v) in feet per second (fps).
    g : float, optional
        Acceleration due to gravity in ft/s^2. Default is 32.2.
        
    Returns:
    --------
    float
        Velocity head (h_v) in feet.
    """
    if velocity_fps <= 0.0:
        return 0.0
    if g <= 0.0:
        raise ValueError("Gravity acceleration constant (g) must be greater than zero.")
        
    h_v = (velocity_fps ** 2) / (2.0 * g)
    return h_v


def calculate_tdh(static_head_ft: float, friction_head_ft: float, velocity_head_ft: float, shock_losses_ft: float = 0.0) -> float:
    """
    Calculates the Total Dynamic Head (TDH) of the system.
    
    Formula:
    H = h_s + h_f + h_v + h_sh
    
    Parameters:
    -----------
    static_head_ft : float
        Vertical static elevation lift (h_s) in feet.
    friction_head_ft : float
        Friction losses (h_f) in feet.
    velocity_head_ft : float
        Velocity head (h_v) in feet.
    shock_losses_ft : float, optional
        Estimated minor losses/shock losses (h_sh) from fittings and valves in feet. Default is 0.0.
        
    Returns:
    --------
    float
        Total Dynamic Head (TDH) in feet.
    """
    return static_head_ft + friction_head_ft + velocity_head_ft + shock_losses_ft


def calculate_brake_horsepower(flow_gpm: float, head_ft: float, efficiency: float, water_density_lb_gal: float = 8.33) -> float:
    """
    Calculates the Brake Horsepower (BHP) required at the pump shaft.
    
    Formula:
    HP_B = (Q * H * 8.33) / (33,000 * E)
    
    Parameters:
    -----------
    flow_gpm : float
        Operating flow rate (Q) in gallons per minute (gpm).
    head_ft : float
        Total Dynamic Head (H) in feet.
    efficiency : float
        Pump efficiency (E) as a decimal fraction (e.g., 0.75 for 75%).
    water_density_lb_gal : float, optional
        Density of fluid in lb/gal. Default is 8.33 (clear water).
        
    Returns:
    --------
    float
        Brake Horsepower (HP) required.
    """
    if flow_gpm <= 0.0 or head_ft <= 0.0:
        return 0.0
        
    if efficiency <= 0.0 or efficiency > 1.0:
        raise ValueError("Pump efficiency (E) must be expressed as a decimal fraction between 0.0 and 1.0 exclusive of zero.")
        
    bhp = (flow_gpm * head_ft * water_density_lb_gal) / (33000.0 * efficiency)
    return bhp


def scale_pump_by_speed(flow_gpm: float, head_ft: float, power_hp: float, speed_rpm1: float, speed_rpm2: float) -> tuple[float, float, float]:
    """
    Scales flow, head, and power according to centrifugal pump Affinity Laws when speed changes.
    
    Formulas:
    Q2 = Q1 * (N2 / N1)
    H2 = H1 * (N2 / N1)^2
    P2 = P1 * (N2 / N1)^3
    
    Parameters:
    -----------
    flow_gpm : float
        Initial flow rate (Q1) in gpm.
    head_ft : float
        Initial head (H1) in feet.
    power_hp : float
        Initial power (P1) in HP (Brake Horsepower).
    speed_rpm1 : float
        Initial pump speed (N1) in RPM.
    speed_rpm2 : float
        New target pump speed (N2) in RPM.
        
    Returns:
    --------
    tuple(float, float, float)
        - scaled_flow (gpm)
        - scaled_head (feet)
        - scaled_power (HP)
    """
    if speed_rpm1 <= 0.0 or speed_rpm2 <= 0.0:
        raise ValueError("Pump speeds must be greater than zero.")
        
    speed_ratio = speed_rpm2 / speed_rpm1
    
    scaled_flow = flow_gpm * speed_ratio
    scaled_head = head_ft * (speed_ratio ** 2)
    scaled_power = power_hp * (speed_ratio ** 3)
    
    return scaled_flow, scaled_head, scaled_power


# ==========================================
# 📊 TEXTBOOK LOOKUP MATRICES AND HELPER FUNCTIONS
# ==========================================

# Mapping of nominal pipe size (inches) to actual Schedule 40 inside diameter (inches)
NOMINAL_TO_ACTUAL_ID = {
    0.5: 0.622,
    1.0: 1.049,
    2.0: 2.067,
    3.0: 3.068,
    4.0: 4.026,
    5.0: 5.047,
    6.0: 6.065
}

# Table 5.1: Equivalent length of straight pipe (ft) for fittings (nominal sizes 1/2" to 6")
FITTING_EQUIVALENT_TABLE = {
    "90_ell": {0.5: 1.5, 1.0: 2.7, 2.0: 5.5, 3.0: 8.0, 4.0: 11.0, 5.0: 14.0, 6.0: 16.0},
    "45_ell": {0.5: 0.8, 1.0: 1.3, 2.0: 2.5, 3.0: 3.8, 4.0: 5.0, 5.0: 6.3, 6.0: 7.5},
    "long_ell": {0.5: 1.0, 1.0: 1.7, 2.0: 3.5, 3.0: 5.2, 4.0: 7.0, 5.0: 9.0, 6.0: 11.0},
    "tee_straight": {0.5: 1.0, 1.0: 1.7, 2.0: 3.5, 3.0: 5.2, 4.0: 7.0, 5.0: 9.0, 6.0: 11.0},
    "tee_side": {0.5: 3.3, 1.0: 5.7, 2.0: 12.0, 3.0: 17.0, 4.0: 22.0, 5.0: 27.0, 6.0: 33.0},
    "gate_valve_open": {0.5: 0.4, 1.0: 0.6, 2.0: 1.2, 3.0: 1.7, 4.0: 2.3, 5.0: 2.9, 6.0: 3.5},
    "check_valve": {0.5: 4.0, 1.0: 8.0, 2.0: 19.0, 3.0: 32.0, 4.0: 43.0, 5.0: 58.0, 6.0: 100.0}
}

# Table 5.2: Friction loss, in feet of head per 100 ft of old pipe (C = 100)
FRICTION_LOSS_TABLE = {
    0.5: {
        2: 7.4,
        4: 27.0,
        6: 57.0,
        8: 98.0,
        10: 147.0
    },
    1.0: {
        4: 2.14,
        6: 4.55,
        8: 7.80,
        10: 11.70,
        15: 25.00,
        20: 42.00,
        30: 89.00,
        40: 152.00
    },
    2.0: {
        6: 0.20,
        8: 0.33,
        10: 0.50,
        15: 1.08,
        20: 1.82,
        30: 3.84,
        40: 6.60,
        50: 9.90,
        60: 13.90,
        80: 23.70,
        100: 35.80,
        150: 76.00,
        200: 129.00
    },
    3.0: {
        10: 0.07,
        15: 0.15,
        20: 0.25,
        30: 0.54,
        40: 0.91,
        50: 1.38,
        60: 1.94,
        80: 3.30,
        100: 4.98,
        150: 10.60,
        200: 18.00,
        250: 27.20,
        300: 38.00,
        350: 50.60,
        400: 64.70,
        450: 80.50,
        500: 97.80,
        600: 137.00
    },
    4.0: {
        20: 0.06,
        30: 0.13,
        40: 0.22,
        50: 0.34,
        60: 0.47,
        80: 0.81,
        100: 1.23,
        150: 2.61,
        200: 4.43,
        250: 6.76,
        300: 9.30,
        350: 12.50,
        400: 16.00,
        450: 19.90,
        500: 24.10,
        600: 33.80,
        700: 45.00,
        800: 57.60,
        900: 71.60
    },
    5.0: {
        30: 0.04,
        40: 0.08,
        50: 0.11,
        60: 0.16,
        80: 0.27,
        100: 0.41,
        150: 0.88,
        200: 1.50,
        250: 2.27,
        300: 3.17,
        350: 4.22,
        400: 5.40,
        450: 6.65,
        500: 8.15,
        600: 11.70,
        700: 15.20,
        800: 19.40,
        900: 24.20,
        1000: 29.40,
        1200: 41.10
    },
    6.0: {
        50: 0.05,
        60: 0.07,
        80: 0.11,
        100: 0.17,
        150: 0.37,
        200: 0.62,
        250: 0.94,
        300: 1.30,
        350: 1.74,
        400: 2.22,
        450: 2.76,
        500: 3.36,
        600: 4.70,
        700: 6.25,
        800: 8.00,
        900: 9.95,
        1000: 12.10,
        1200: 16.90
    }
}


def _normalize_diameter(diameter) -> float:
    """
    Helper function to normalize input diameter strings or numbers to floats
    matching the lookup table keys (0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0).
    """
    if isinstance(diameter, str):
        cleaned = diameter.strip().replace(" ", "")
        if cleaned == "1/2" or cleaned == "0.5":
            val = 0.5
        else:
            try:
                val = float(cleaned)
            except ValueError:
                raise ValueError(f"Invalid nominal diameter: {diameter}. Must be a number or '1/2'.")
    else:
        try:
            val = float(diameter)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid nominal diameter: {diameter}. Must be a numeric type.")
            
    # Check if the float matches our standardized columns
    valid_sizes = {0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0}
    if val in valid_sizes:
        return val
        
    # Attempt to round/match standard float
    for sz in valid_sizes:
        if abs(sz - val) < 1e-4:
            return sz
            
    raise ValueError(f"Nominal diameter {diameter} is not tabulated. Supported sizes: 1/2 (0.5), 1, 2, 3, 4, 5, 6 inches.")


def get_fitting_equivalent(fitting_type: str, nominal_diameter) -> float:
    """
    Retrieves the equivalent length of straight pipe (ft) for a given fitting type and nominal size.
    Reference: Table 5.1
    
    Parameters:
    -----------
    fitting_type : str
        Type of fitting (e.g., '90_ell', '45_ell', 'long_ell', 'tee_straight', 'tee_side', 'gate_valve_open', 'check_valve').
    nominal_diameter : float/int/str
        Nominal diameter in inches. E.g., 2, 2.0, '2', '1/2', 0.5.
        
    Returns:
    --------
    float
        Equivalent length in feet of straight pipe.
    """
    # Normalize fitting type key
    clean_fitting = fitting_type.lower().strip().replace(" ", "_").replace("°", "").replace("-", "_")
    
    # Map common aliases
    fitting_map = {
        "90_ell": "90_ell",
        "90ell": "90_ell",
        "90_degree_ell": "90_ell",
        "45_ell": "45_ell",
        "45ell": "45_ell",
        "45_degree_ell": "45_ell",
        "long_ell": "long_ell",
        "longell": "long_ell",
        "tee_straight": "tee_straight",
        "teestraight": "tee_straight",
        "tee_side": "tee_side",
        "teeside": "tee_side",
        "gate_valve": "gate_valve_open",
        "gate_valve_open": "gate_valve_open",
        "gatevalve": "gate_valve_open",
        "check_valve": "check_valve",
        "checkvalve": "check_valve"
    }
    
    mapped_fitting = fitting_map.get(clean_fitting)
    if not mapped_fitting:
        valid_fittings = ", ".join(sorted(list(set(fitting_map.values()))))
        raise ValueError(f"Unknown fitting type '{fitting_type}'. Supported: {valid_fittings}")
        
    norm_diam = _normalize_diameter(nominal_diameter)
    
    return FITTING_EQUIVALENT_TABLE[mapped_fitting][norm_diam]


def get_friction_loss_per_100ft(flow_gpm: float, nominal_diameter, allow_formula_fallback: bool = True) -> float:
    """
    Retrieves the friction loss in feet per 100 ft of old pipe (C = 100) from Table 5.2.
    Implements linear interpolation for flow rates between tabulated bounds, and can fall back
    to the Hazen-Williams formula for out-of-bounds rates.
    
    Parameters:
    -----------
    flow_gpm : float
        Liquid flow rate in gpm.
    nominal_diameter : float/int/str
        Nominal pipe diameter in inches.
    allow_formula_fallback : bool, optional
        If True, flow rates exceeding the tabulated maximum will calculate using the
        theoretical Hazen-Williams equation based on Schedule 40 inside diameters.
        If False, a ValueError will be raised for out-of-bounds rates.
        Default is True.
        
    Returns:
    --------
    float
        Friction loss in feet of head per 100 ft of pipe.
    """
    if flow_gpm <= 0.0:
        return 0.0
        
    norm_diam = _normalize_diameter(nominal_diameter)
    
    # Retrieve flow-to-loss mapping for this diameter
    diameter_data = FRICTION_LOSS_TABLE[norm_diam]
    tabulated_flows = sorted(list(diameter_data.keys()))
    
    # Perfect match check
    if flow_gpm in diameter_data:
        return diameter_data[flow_gpm]
        
    # Minimum flow interpolation (from 0 flow = 0 loss, up to the first tabulated flow)
    min_flow = tabulated_flows[0]
    if flow_gpm < min_flow:
        min_loss = diameter_data[min_flow]
        # Linear interpolation between (0, 0) and (min_flow, min_loss)
        return (flow_gpm / min_flow) * min_loss
        
    # Normal interpolation between bounds
    max_flow = tabulated_flows[-1]
    if flow_gpm < max_flow:
        # Find bounds
        flow_low = min_flow
        flow_high = max_flow
        for f in tabulated_flows:
            if f < flow_gpm:
                flow_low = f
            elif f > flow_gpm:
                flow_high = f
                break
                
        loss_low = diameter_data[flow_low]
        loss_high = diameter_data[flow_high]
        
        # Linear interpolation formula
        interpolated_loss = loss_low + (flow_gpm - flow_low) * (loss_high - loss_low) / (flow_high - flow_low)
        return interpolated_loss
        
    # Flow exceeds maximum tabulated value
    if allow_formula_fallback:
        actual_id = NOMINAL_TO_ACTUAL_ID[norm_diam]
        # Table 5.2 is specifically for C = 100
        return calculate_friction_head(flow_gpm=flow_gpm, pipe_id_in=actual_id, length_ft=100.0, c_factor=100.0)
    else:
        raise ValueError(
            f"Flow rate {flow_gpm} GPM exceeds the maximum tabulated flow of {max_flow} GPM "
            f"for nominal diameter {nominal_diameter} inches."
        )


def find_operating_point(
    flow_curve: list[float],
    head_curve: list[float],
    efficiency_curve: list[float],
    pipe_length_ft: float,
    nominal_diameter,
    static_head_ft: float,
    c_factor: float = 100.0,
    shock_losses_ft: float = 0.0
) -> dict:
    """
    Finds the intersection operating point of a pump curve and a system curve.
    
    Parameters:
    -----------
    flow_curve : list of float
        Flow rates of the pump curve (GPM).
    head_curve : list of float
        Heads of the pump curve (ft).
    efficiency_curve : list of float
        Pump efficiencies (expressed in percent, e.g. 75.0 for 75%).
    pipe_length_ft : float
        Length of pipe in feet.
    nominal_diameter : float/int/str
        Nominal pipe diameter.
    static_head_ft : float
        Static lift in feet.
    c_factor : float, optional
        Roughness C-Factor. Default is 100.0.
    shock_losses_ft : float, optional
        Shock losses in feet. Default is 0.0.
        
    Returns:
    --------
    dict
        Dictionary containing operating point telemetry:
        - 'flow_gpm': Operating flow rate (gpm), or 0 if no intersection.
        - 'head_ft': Operating head (ft).
        - 'efficiency': Operating pump efficiency (decimal, e.g., 0.75).
        - 'bhp': Required Brake Horsepower.
        - 'status': Status message ('success', 'no_flow', or 'out_of_bounds').
    """
    if len(flow_curve) < 2:
        return {
            "flow_gpm": 0.0,
            "head_ft": static_head_ft + shock_losses_ft,
            "efficiency": 0.0,
            "bhp": 0.0,
            "status": "error",
            "message": "At least two coordinates are required to define a pump curve."
        }

    # Sort curves by flow to ensure monotonic scan
    curve_data = sorted(zip(flow_curve, head_curve, efficiency_curve), key=lambda x: x[0])
    flow_curve = [x[0] for x in curve_data]
    head_curve = [x[1] for x in curve_data]
    efficiency_curve = [x[2] for x in curve_data]

    # Linear interpolation helper for pump curves
    def interpolate_pump_head(q):
        if q <= flow_curve[0]:
            return head_curve[0]
        if q >= flow_curve[-1]:
            return head_curve[-1]
        for idx in range(len(flow_curve) - 1):
            if flow_curve[idx] <= q <= flow_curve[idx + 1]:
                q1, q2 = flow_curve[idx], flow_curve[idx + 1]
                h1, h2 = head_curve[idx], head_curve[idx + 1]
                return h1 + (q - q1) * (h2 - h1) / (q2 - q1)
        return head_curve[0]

    def interpolate_pump_eff(q):
        if q <= flow_curve[0]:
            return efficiency_curve[0]
        if q >= flow_curve[-1]:
            return efficiency_curve[-1]
        for idx in range(len(flow_curve) - 1):
            if flow_curve[idx] <= q <= flow_curve[idx + 1]:
                q1, q2 = flow_curve[idx], flow_curve[idx + 1]
                e1, e2 = efficiency_curve[idx], efficiency_curve[idx + 1]
                return e1 + (q - q1) * (e2 - e1) / (q2 - q1)
        return efficiency_curve[0]

    # Evaluate system head at flow q
    def get_system_head(q):
        if q <= 0:
            return static_head_ft + shock_losses_ft
        norm_diam = _normalize_diameter(nominal_diameter)
        # Table 5.2 friction values are for C=100. Apply roughness correction:
        # loss = loss_C100 * (100 / C)^1.85
        loss_per_100ft_c100 = get_friction_loss_per_100ft(q, norm_diam, allow_formula_fallback=True)
        loss_per_100ft = loss_per_100ft_c100 * (100.0 / c_factor)**1.85
        
        # Friction head
        hf = loss_per_100ft * (pipe_length_ft / 100.0)
        
        # Velocity head
        vel, _, _ = calculate_velocity(q, norm_diam)
        hv = calculate_velocity_head(vel)
        
        return static_head_ft + hf + hv + shock_losses_ft

    # Check shutoff head
    shutoff_head = interpolate_pump_head(0)
    sys_shutoff_head = get_system_head(0)
    if shutoff_head < sys_shutoff_head:
        return {
            "flow_gpm": 0.0,
            "head_ft": sys_shutoff_head,
            "efficiency": 0.0,
            "bhp": 0.0,
            "status": "no_flow",
            "message": f"Pump shutoff head ({shutoff_head:.1f} ft) is less than static lift ({sys_shutoff_head:.1f} ft). Pump cannot overcome static lift."
        }

    # Solve H_pump(q) = H_sys(q) by scanning flow values
    max_q = flow_curve[-1]
    prev_diff = shutoff_head - sys_shutoff_head
    prev_q = 0.0
    
    step = 0.2  # high resolution scan
    q = step
    found = False
    opt_q = 0.0
    
    while q <= max_q:
        h_p = interpolate_pump_head(q)
        h_s = get_system_head(q)
        diff = h_p - h_s
        if diff == 0:
            opt_q = q
            found = True
            break
        elif (prev_diff > 0 and diff < 0) or (prev_diff < 0 and diff > 0):
            opt_q = prev_q + (q - prev_q) * (prev_diff) / (prev_diff - diff)
            found = True
            break
        prev_diff = diff
        prev_q = q
        q += step
        
    if not found:
        h_p_max = interpolate_pump_head(max_q)
        h_s_max = get_system_head(max_q)
        if h_p_max > h_s_max:
            opt_eff_percent = interpolate_pump_eff(max_q)
            opt_eff = max(0.01, opt_eff_percent / 100.0)
            return {
                "flow_gpm": max_q,
                "head_ft": h_p_max,
                "efficiency": opt_eff,
                "bhp": calculate_brake_horsepower(max_q, h_p_max, opt_eff),
                "status": "out_of_bounds",
                "message": "System curve intersects beyond the maximum defined flow rate of the pump curve."
            }
        else:
            return {
                "flow_gpm": 0.0,
                "head_ft": sys_shutoff_head,
                "efficiency": 0.0,
                "bhp": 0.0,
                "status": "no_flow",
                "message": "Pump performance lies entirely below the system requirements. No operational point found."
            }
            
    opt_head = interpolate_pump_head(opt_q)
    opt_eff_percent = interpolate_pump_eff(opt_q)
    opt_eff = max(0.01, opt_eff_percent / 100.0)
    opt_bhp = calculate_brake_horsepower(opt_q, opt_head, opt_eff)
    
    return {
        "flow_gpm": opt_q,
        "head_ft": opt_head,
        "efficiency": opt_eff,
        "bhp": opt_bhp,
        "status": "success",
        "message": f"Operating point found at {opt_q:.2f} GPM and {opt_head:.2f} ft of head."
    }


def optimize_pipe_diameters(
    flow_gpm: float,
    length_ft: float,
    daily_hours: float,
    diameters_list: list[float],
    c_factor: float = 100.0,
    tariff: float = 0.08,
    pump_eff: float = 0.75,
    motor_eff: float = 0.90
) -> list[dict]:
    """
    Optimizes and compares friction losses, fluid velocities, and power operating costs
    across a list of nominal pipe diameters.
    
    Parameters:
    -----------
    flow_gpm : float
        Pumping flow rate (GPM).
    length_ft : float
        Total pipeline equivalent length (ft).
    daily_hours : float
        Daily operational runtime of the pump (hours/day).
    diameters_list : list of float
        Selected nominal pipe sizes to compare.
    c_factor : float, optional
        Roughness C-Factor. Default is 100.0.
    tariff : float, optional
        Electricity tariff in $/kW-hr. Default is 0.08.
    pump_eff : float, optional
        Target pump efficiency. Default is 0.75 (75%).
    motor_eff : float, optional
        Target motor efficiency. Default is 0.90 (90%).
        
    Returns:
    --------
    list of dict
        Comparison dictionary records for each diameter.
    """
    comparison_results = []
    
    for d_nom in diameters_list:
        norm_diam = _normalize_diameter(d_nom)
        actual_id = NOMINAL_TO_ACTUAL_ID[norm_diam]
        
        # Fluid velocity check
        vel_fps, discharge_warn, discharge_msg = calculate_velocity(flow_gpm, actual_id, is_suction=False)
        suc_vel_fps, suction_warn, suction_msg = calculate_velocity(flow_gpm, actual_id, is_suction=True)
        
        # Friction head loss (Table 5.2 lookup with correction factor)
        roughness_corr = (100.0 / c_factor) ** 1.85
        loss_100ft_c100 = get_friction_loss_per_100ft(flow_gpm, norm_diam, allow_formula_fallback=True)
        loss_100ft = loss_100ft_c100 * roughness_corr
        total_friction_loss = loss_100ft * (length_ft / 100.0)
        
        # Power required to overcome friction
        bhp_f = calculate_brake_horsepower(flow_gpm, total_friction_loss, pump_eff)
        power_kw = (bhp_f * 0.7457) / motor_eff
        
        # Annual energy calculations
        annual_kwh = power_kw * daily_hours * 365.0
        annual_cost = annual_kwh * tariff
        
        # Safety limit checks
        pass_suction = suc_vel_fps <= 8.0
        pass_discharge = vel_fps <= 15.0
        
        comparison_results.append({
            "nominal_diameter": d_nom,
            "actual_id": actual_id,
            "velocity_fps": vel_fps,
            "suction_velocity_fps": suc_vel_fps,
            "friction_loss_per_100ft": loss_100ft,
            "total_friction_head_ft": total_friction_loss,
            "bhp_friction": bhp_f,
            "power_friction_kw": power_kw,
            "annual_energy_kwh": annual_kwh,
            "annual_operating_cost": annual_cost,
            "pass_suction": pass_suction,
            "pass_discharge": pass_discharge,
            "status": "PASS" if (pass_suction and pass_discharge) else "FAIL",
            "message": f"Suction: {suc_vel_fps:.1f} fps ({'OK' if pass_suction else 'HIGH'}), Discharge: {vel_fps:.1f} fps ({'OK' if pass_discharge else 'HIGH'})"
        })
        
    return comparison_results


def solve_horizontal_slices_dewatering(
    intervals: list[dict],
    inflow_gpm: float,
    pump_curve_flow: list[float],
    pump_curve_head: list[float],
    pump_curve_eff: list[float],
    num_stages: int,
    pipe_length_ft: float,
    nominal_diameter,
    c_factor: float = 100.0,
    tariff: float = 0.08,
    motor_eff: float = 0.90,
    initial_depth_ft: float = 25.0
) -> dict:
    """
    Computes mine dewatering timelines and costs using the Method of Horizontal Slices.
    
    Parameters:
    -----------
    intervals : list of dict
        Each dict has 'height_ft' (float) and 'area_sqft' (float). Ordered top to bottom.
    inflow_gpm : float
        Continuous ground water inflow rate (GPM).
    pump_curve_flow : list of float
        Flow curve coordinates of the pump.
    pump_curve_head : list of float
        Single-stage head curve coordinates.
    pump_curve_eff : list of float
        Single-stage efficiency coordinates (%).
    num_stages : int
        Number of stages (heads are arithmetically additive).
    pipe_length_ft : float
        Discharge pipe equivalent length.
    nominal_diameter : float/int/str
        Pipe nominal diameter size.
    c_factor : float, optional
        Roughness C-Factor. Default is 100.0.
    tariff : float, optional
        Electricity tariff in $/kW-hr. Default is 0.08.
    motor_eff : float, optional
        Motor efficiency. Default is 0.90.
    initial_depth_ft : float, optional
        Distance from surface/discharge collar to initial water surface. Default 25.0 ft.
        
    Returns:
    --------
    dict
        Dewatering calculation summary and plots data.
    """
    # Scale single-stage pump head curve by number of stages (heads add in series)
    scaled_head_curve = [h * num_stages for h in pump_curve_head]
    
    total_time_hours = 0.0
    total_energy_kwh = 0.0
    total_cost = 0.0
    total_volume_gal = 0.0
    
    current_depth = initial_depth_ft
    drawdown_curve = [(0.0, current_depth)]
    interval_details = []
    
    for i, interval in enumerate(intervals):
        h_i = float(interval.get("height_ft", 0.0))
        area_i = float(interval.get("area_sqft", 0.0))
        
        if h_i <= 0.0 or area_i <= 0.0:
            continue
            
        # 1. Average static lift for this horizontal slice
        depth_avg = current_depth + h_i / 2.0
        
        # 2. Intersect curve to find average pumping flow rate Qavg
        res_op = find_operating_point(
            flow_curve=pump_curve_flow,
            head_curve=scaled_head_curve,
            efficiency_curve=pump_curve_eff,
            pipe_length_ft=pipe_length_ft,
            nominal_diameter=nominal_diameter,
            static_head_ft=depth_avg,
            c_factor=c_factor,
            shock_losses_ft=0.0
        )
        
        if res_op["status"] != "success":
            return {
                "status": "error",
                "message": f"Dewatering stalled at Interval {i+1} (Depth {current_depth:.1f} ft to {current_depth + h_i:.1f} ft). "
                           f"Reason: {res_op['message']}. Try increasing pump stages, increasing pipe diameter, or reducing flow rate."
            }
            
        q_avg = res_op["flow_gpm"]
        head_avg = res_op["head_ft"]
        eff_avg = res_op["efficiency"]
        bhp_avg = res_op["bhp"]
        
        # 3. Calculate standing water volume
        vol_gal = area_i * h_i * 7.48
        total_volume_gal += vol_gal
        
        # 4. Inflow correction dewatering rate
        q_net = q_avg - inflow_gpm
        if q_net <= 0.0:
            return {
                "status": "error",
                "message": f"Dewatering impossible at Interval {i+1}. Inflow rate ({inflow_gpm:.1f} GPM) "
                           f"exceeds or equals pump flow rate ({q_avg:.1f} GPM). Pump fleet cannot drain the mine."
            }
            
        # 5. Calculate time to drain interval
        t_minutes = vol_gal / q_net
        t_hours = t_minutes / 60.0
        
        # 6. Electrical Power Consumption
        power_kw = (bhp_avg * 0.7457) / motor_eff
        energy_kwh = power_kw * t_hours
        cost = energy_kwh * tariff
        
        total_time_hours += t_hours
        total_energy_kwh += energy_kwh
        total_cost += cost
        
        current_depth += h_i
        drawdown_curve.append((total_time_hours, current_depth))
        
        interval_details.append({
            "interval_idx": i + 1,
            "height_ft": h_i,
            "area_sqft": area_i,
            "static_head_ft": depth_avg,
            "volume_gal": vol_gal,
            "flow_gpm": q_avg,
            "head_ft": head_avg,
            "efficiency": eff_avg,
            "bhp": bhp_avg,
            "time_hours": t_hours,
            "energy_kwh": energy_kwh,
            "cost": cost
        })
        
    # Representative system pumping rate (standing water + inflow) / time
    if total_time_hours > 0.0:
        rep_gpm = total_volume_gal / (total_time_hours * 60.0) + inflow_gpm
    else:
        rep_gpm = 0.0
        
    return {
        "status": "success",
        "total_time_hours": total_time_hours,
        "total_volume_gal": total_volume_gal,
        "representative_gpm": rep_gpm,
        "total_energy_kwh": total_energy_kwh,
        "total_cost": total_cost,
        "interval_details": interval_details,
        "drawdown_curve": drawdown_curve
    }


