import engine

def test_original_formulas():
    # Friction head from Hazen-Williams formula directly
    hf = engine.calculate_friction_head(flow_gpm=100.0, pipe_id_in=2.0, length_ft=100.0, c_factor=100.0)
    expected_hf = (0.2083 * (100.0/100.0)**1.85 * (100.0**1.85 / 2.0**4.8655)) * (100.0/100.0)
    assert abs(hf - expected_hf) < 1e-6

    # Velocity and safety limits
    v, warn_flag, _ = engine.calculate_velocity(flow_gpm=100.0, pipe_id_in=2.0, is_suction=True)
    assert abs(v - 10.2125) < 1e-4
    assert warn_flag == True

    # Velocity head
    hv = engine.calculate_velocity_head(velocity_fps=10.2125)
    assert abs(hv - (10.2125**2 / 64.4)) < 1e-4

    # BHP
    bhp = engine.calculate_brake_horsepower(flow_gpm=100.0, head_ft=89.4319, efficiency=0.70)
    expected_bhp = (100.0 * 89.4319 * 8.33) / (33000.0 * 0.70)
    assert abs(bhp - expected_bhp) < 1e-6

def test_fitting_lookups():
    print("Testing Table 5.1 lookup values...")
    # Exact matching
    assert engine.get_fitting_equivalent("check_valve", 2.0) == 19.0
    assert engine.get_fitting_equivalent("90_ell", 0.5) == 1.5
    
    # Normalized strings and aliases
    assert engine.get_fitting_equivalent("Check Valve", "2") == 19.0
    assert engine.get_fitting_equivalent("90° ell", "1/2") == 1.5
    assert engine.get_fitting_equivalent("gate valve open", 6.0) == 3.5
    print("Fitting lookups passed!")

def test_friction_loss_lookups():
    print("Testing Table 5.2 lookup and linear interpolation...")
    # 1. Exact match in table: 100 gpm, 2" pipe -> 35.80 ft/100ft
    loss_exact = engine.get_friction_loss_per_100ft(100.0, 2.0)
    print(f"Exact lookup (100 gpm, 2\"): {loss_exact:.2f} (Expected: 35.80)")
    assert abs(loss_exact - 35.80) < 1e-6
    
    # 2. Linear interpolation between 60 gpm (13.90) and 80 gpm (23.70) for 2" pipe
    # Flow = 70.0 GPM. Expected: 13.90 + 0.5 * (23.70 - 13.90) = 18.80
    loss_interp = engine.get_friction_loss_per_100ft(70.0, 2.0)
    print(f"Interpolated lookup (70 gpm, 2\"): {loss_interp:.2f} (Expected: 18.80)")
    assert abs(loss_interp - 18.80) < 1e-6

    # 3. Minimum flow interpolation (below first entry: e.g. 1 gpm for 1/2" pipe)
    # 0 gpm is 0 loss. 2 gpm is 7.4. Expected for 1 gpm: 3.70
    loss_below_min = engine.get_friction_loss_per_100ft(1.0, 0.5)
    print(f"Below minimum flow (1 gpm, 1/2\"): {loss_below_min:.2f} (Expected: 3.70)")
    assert abs(loss_below_min - 3.70) < 1e-6

    # 4. Out of bounds flow (above maximum) with formula fallback
    # Maximum for 2\" is 200 gpm. 300 gpm should fallback to Hazen-Williams with actual ID (2.067\")
    loss_above_max = engine.get_friction_loss_per_100ft(300.0, 2.0, allow_formula_fallback=True)
    expected_fallback = engine.calculate_friction_head(flow_gpm=300.0, pipe_id_in=2.067, length_ft=100.0, c_factor=100.0)
    print(f"Above max flow (300 gpm, 2\" - fallback): {loss_above_max:.4f} (Expected: {expected_fallback:.4f})")
    assert abs(loss_above_max - expected_fallback) < 1e-6
    
    # Check that it throws if fallback is disabled
    try:
        engine.get_friction_loss_per_100ft(300.0, 2.0, allow_formula_fallback=False)
        assert False, "Should raise ValueError when fallback is disabled!"
    except ValueError as e:
        print(f"Correctly raised ValueError as expected: {e}")

    print("Friction loss lookups and interpolation passed!")

def test_pipe_optimizer():
    print("Testing Pipe Diameter Optimizer...")
    results = engine.optimize_pipe_diameters(
        flow_gpm=150.0,
        length_ft=1000.0,
        daily_hours=12.0,
        diameters_list=[2.0, 3.0, 4.0, 5.0, 6.0],
        c_factor=100.0,
        tariff=0.08,
        pump_eff=0.75,
        motor_eff=0.90
    )
    
    # Check that 5 sizes are returned
    assert len(results) == 5
    # Check that smaller pipes have higher friction losses and higher annual costs
    cost_2in = next(r["annual_operating_cost"] for r in results if r["nominal_diameter"] == 2.0)
    cost_6in = next(r["annual_operating_cost"] for r in results if r["nominal_diameter"] == 6.0)
    print(f"Annual cost to overcome friction in 2\" pipe: ${cost_2in:.2f}")
    print(f"Annual cost to overcome friction in 6\" pipe: ${cost_6in:.2f}")
    assert cost_2in > cost_6in
    print("Pipe Optimizer tests passed!")

def test_horizontal_slices_dewatering():
    print("Testing Method of Horizontal Slices dewatering solver...")
    # Define simple mine intervals
    intervals = [
        {"height_ft": 100.0, "area_sqft": 1000.0},
        {"height_ft": 50.0, "area_sqft": 500.0}
    ]
    # Simple pump curves
    q_curve = [0.0, 100.0, 200.0, 300.0]
    h_curve = [300.0, 250.0, 180.0, 80.0]
    e_curve = [0.0, 60.0, 75.0, 50.0]
    
    res = engine.solve_horizontal_slices_dewatering(
        intervals=intervals,
        inflow_gpm=50.0,
        pump_curve_flow=q_curve,
        pump_curve_head=h_curve,
        pump_curve_eff=e_curve,
        num_stages=1,
        pipe_length_ft=500.0,
        nominal_diameter=3.0,
        c_factor=100.0,
        tariff=0.08,
        motor_eff=0.90,
        initial_depth_ft=50.0
    )
    
    assert res["status"] == "success"
    print(f"Total dewatering hours calculated: {res['total_time_hours']:.2f} hours")
    print(f"Total operating cost: ${res['total_cost']:.2f}")
    assert res["total_time_hours"] > 0.0
    assert len(res["interval_details"]) == 2
    print("Dewatering solver tests passed!")

if __name__ == "__main__":
    print("Running Lookup & Interpolation Tests...")
    test_original_formulas()
    test_fitting_lookups()
    test_friction_loss_lookups()
    test_pipe_optimizer()
    test_horizontal_slices_dewatering()
    print("ALL TESTS PASSED SUCCESSFULLY!")
