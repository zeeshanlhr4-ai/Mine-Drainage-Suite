import streamlit as st
import pandas as pd
import numpy as np
import engine

# Set page configuration with a custom title and layout
st.set_page_config(
    page_title="Mine Hydraulics & Drainage Selection Suite",
    page_icon="⛏️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Custom CSS Injection for high-fidelity styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono&display=swap');
    
    /* Apply Inter font to the body and markdown elements */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Inter', sans-serif;
    }
    
    /* Sleek gradient background for top title container (theme-responsive) */
    .header-container {
        background: linear-gradient(135deg, var(--secondary-background-color) 0%, rgba(128, 128, 128, 0.05) 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        border-left: 5px solid var(--primary-color);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    
    .header-title {
        color: var(--text-color) !important;
        font-size: 2rem !important; /* 32px standard font size */
        font-weight: 700 !important;
        margin: 0 !important;
        padding-bottom: 0.5rem;
    }
    
    .header-subtitle {
        color: var(--text-color) !important;
        font-size: 1rem !important;
        font-weight: 400 !important;
        margin: 0 !important;
        opacity: 0.8;
    }

    /* Tab styling cards (theme-responsive) */
    .card {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
    
    .card-title {
        color: var(--text-color);
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        border-bottom: 1px solid rgba(128, 128, 128, 0.15);
        padding-bottom: 0.5rem;
    }
    
    .card-content {
        color: var(--text-color);
        font-size: 0.95rem;
        line-height: 1.6;
        opacity: 0.9;
    }

    .badge {
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .badge-input {
        background-color: rgba(59, 130, 246, 0.15);
        color: var(--primary-color);
    }

    .badge-output {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10b981;
    }

    /* Custom Section Title with bottom underline border (theme-responsive) */
    .section-title {
        font-size: 22px !important;
        font-weight: 600 !important;
        color: var(--text-color);
        border-bottom: 2.5px solid var(--primary-color);
        padding-bottom: 0.5rem;
        margin-top: 1rem;
        margin-bottom: 1.5rem;
    }

    /* Custom KPI Metric Cards (theme-responsive) */
    .kpi-card {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.03);
    }
    
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        color: var(--primary-color);
        line-height: 1.2;
    }
    
    .kpi-label {
        font-size: 12px;
        color: var(--text-color);
        opacity: 0.7;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 0.25rem;
    }

    /* Highlight key configurations in the sidebar (theme-responsive) */
    .sidebar-config-section {
        background-color: var(--secondary-background-color);
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(128, 128, 128, 0.2);
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR -----------------
st.sidebar.markdown("""
<div style='display: flex; align-items: center; gap: 0.5rem; color: var(--primary-color);'>
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="36" height="36" fill="none" stroke="currentColor" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round">
        <path d="M 50,50 M 50,20 A 30,30 0 1,1 20,50" />
        <path d="M 20,50 A 30,30 0 0,1 42,21 L 42,5 L 58,5 L 58,21" />
        <circle cx="50" cy="50" r="10" stroke-width="3.5" />
    </svg>
    <span style='font-size: 1.25rem; font-weight: 800; letter-spacing: 0.1em; color: var(--text-color);'>MINEFLOW</span>
</div>
<div style='font-size: 0.7rem; font-weight: 600; letter-spacing: 0.15em; color: var(--text-color); opacity: 0.7; margin-top: -3px; margin-bottom: 1rem;'>HYDRAULICS SUITE</div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")

# Global Config Section
st.sidebar.subheader("⚙️ Global Configurations")

# Global Pipe Roughness (C-Factor)
c_factor = st.sidebar.number_input(
    "Global Pipe Roughness (C-Factor)",
    min_value=10,
    max_value=200,
    value=100,
    step=1,
    help="Hazen-Williams roughness coefficient. Lower values indicate rougher pipes."
)

# Electricity Tariff
tariff = st.sidebar.number_input(
    "Electricity Tariff ($/kW-hr)",
    min_value=0.0,
    max_value=5.0,
    value=0.08,
    step=0.01,
    format="%.3f",
    help="Cost of electrical energy per kilowatt-hour used for pumping cost estimates."
)

# Sidebar info section
st.sidebar.markdown("---")
st.sidebar.info(
    "**Version**: 1.2.0 (Stable)\n\n"
    "This application serves as an industrial-grade engineering suite for mine hydraulics design, "
    "pump evaluations, pipe optimization, and emergency mine drainage scenarios."
)

# ----------------- MAIN DASHBOARD -----------------
# ----------------- BRANDING LOGO BLOCK -----------------
logo_col1, logo_col2 = st.columns([1, 12])
with logo_col1:
    st.markdown("""
    <div style='display: flex; align-items: center; justify-content: center; height: 100%; padding-top: 5px; color: var(--primary-color);'>
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="56" height="56" fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">
            <!-- Volute Casing (Pump spiral) -->
            <path d="M 50,50 M 50,20 A 30,30 0 1,1 20,50" />
            <path d="M 20,50 A 30,30 0 0,1 42,21 L 42,5 L 58,5 L 58,21" />
            <!-- Center Impeller (Hub and blades) -->
            <circle cx="50" cy="50" r="10" stroke-width="3" />
            <path d="M 50,40 L 50,32 M 50,60 L 50,68 M 40,50 L 32,50 M 60,50 L 68,50" />
            <path d="M 43,43 L 37,37 M 57,57 L 63,63 M 43,57 L 37,63 M 57,43 L 63,37" />
            <!-- Connecting pipeline/flow lines -->
            <path d="M 5,50 L 20,50" stroke-dasharray="4,3" />
        </svg>
    </div>
    """, unsafe_allow_html=True)
with logo_col2:
    st.markdown("""
    <div style='display: flex; flex-direction: column; justify-content: center;'>
        <div style='font-size: 1.35rem; font-weight: 800; letter-spacing: 0.15em; color: var(--primary-color); line-height: 1.1;'>MINEFLOW</div>
        <div style='font-size: 0.75rem; font-weight: 600; letter-spacing: 0.2em; color: var(--text-color); opacity: 0.7; margin-top: 1px;'>HYDRAULICS SUITE</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)

# Header Container
st.markdown("""
<div class="header-container">
    <h1 class="header-title">Mine Hydraulics & <span style="color: var(--primary-color);">Drainage Selection Suite</span></h1>
    <p class="header-subtitle">Professional Engineering Design and Evaluation Platform</p>
</div>
""", unsafe_allow_html=True)

# Creating the 4 tabs matching exact titles
tab1, tab2, tab3, tab4 = st.tabs([
    "🆕 Tab 1: New Pump Selection (Sizing)",
    "🔄 Tab 2: Existing Pump Evaluation",
    "📐 Tab 3: Pipe Diameter Optimizer",
    "🚨 Tab 4: Emergency Mine Drainage (Horizontal Slices)"
])

# ----------------- TAB 1 CONTENT -----------------
with tab1:
    st.markdown("<h2 class='section-title'>🆕 New Pump Selection (Sizing)</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📥 System Input Parameters <span class="badge badge-input">Inputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Sizing input parameters
        flow_gpm = st.number_input("Design Flow Rate (GPM)", min_value=1.0, value=150.0, step=10.0, help="Target pumping flow rate.")
        
        c1, c2 = st.columns(2)
        with c1:
            static_suction = st.number_input("Static Suction Lift (ft)", min_value=0.0, value=10.0, step=1.0, help="Vertical distance from water level to pump impeller centerline.")
            suction_len = st.number_input("Suction Pipe Length (ft)", min_value=0.0, value=15.0, step=5.0, help="Total straight pipe length on the suction side.")
        with c2:
            static_discharge = st.number_input("Vertical Discharge Elevation (ft)", min_value=0.0, value=100.0, step=5.0, help="Vertical lift from pump centerline to discharge outlet.")
            discharge_len = st.number_input("Discharge Pipe Length (ft)", min_value=0.0, value=300.0, step=10.0, help="Total straight pipe length on the discharge side.")
            
        pipe_diameter = st.selectbox(
            "Nominal Pipe Diameter",
            options=[2.0, 3.0, 4.0, 5.0, 6.0],
            index=1,
            format_func=lambda x: f"{x:.1f}\" Pipe (Commercial Size)",
            help="Select the standardized nominal pipe size."
        )
        
        target_eff = st.slider("Target Pump Efficiency (%)", min_value=10, max_value=99, value=75, step=1, help="Operating efficiency of the pump at duty point.") / 100.0
        
        # Fitting Counts
        st.markdown("##### Suction Fittings Checklist")
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            suc_ells = st.number_input("Suction 90° Ells", min_value=0, value=1, step=1)
        with fc2:
            suc_gate = st.number_input("Suction Gate Valves", min_value=0, value=1, step=1)
        with fc3:
            suc_check = st.number_input("Suction Check Valves", min_value=0, value=0, step=1)
            
        st.markdown("##### Discharge Fittings Checklist")
        dc1, dc2, dc3 = st.columns(3)
        with dc1:
            disc_ells = st.number_input("Discharge 90° Ells", min_value=0, value=3, step=1)
        with dc2:
            disc_gate = st.number_input("Discharge Gate Valves", min_value=0, value=1, step=1)
        with dc3:
            disc_check = st.number_input("Discharge Check Valves", min_value=0, value=1, step=1)

    with col2:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📤 Pumping & Sizing Output Report <span class="badge badge-output">Outputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        try:
            # Sizing Calculations
            # 1. Equivalent Lengths (Table 5.1 lookup)
            suc_eq_ells = suc_ells * engine.get_fitting_equivalent("90_ell", pipe_diameter)
            suc_eq_gate = suc_gate * engine.get_fitting_equivalent("gate_valve_open", pipe_diameter)
            suc_eq_check = suc_check * engine.get_fitting_equivalent("check_valve", pipe_diameter)
            total_suc_length = suction_len + suc_eq_ells + suc_eq_gate + suc_eq_check
            
            disc_eq_ells = disc_ells * engine.get_fitting_equivalent("90_ell", pipe_diameter)
            disc_eq_gate = disc_gate * engine.get_fitting_equivalent("gate_valve_open", pipe_diameter)
            disc_eq_check = disc_check * engine.get_fitting_equivalent("check_valve", pipe_diameter)
            total_disc_length = discharge_len + disc_eq_ells + disc_eq_gate + disc_eq_check
            
            # 2. Friction Losses (Table 5.2 lookup with roughness C-factor correction)
            # Table 5.2 friction values are based on C = 100. Friction loss varies as (100 / C)^1.85
            roughness_corr = (100.0 / c_factor) ** 1.85
            
            suc_friction_100ft = engine.get_friction_loss_per_100ft(flow_gpm, pipe_diameter) * roughness_corr
            suc_friction_head = suc_friction_100ft * (total_suc_length / 100.0)
            
            disc_friction_100ft = engine.get_friction_loss_per_100ft(flow_gpm, pipe_diameter) * roughness_corr
            disc_friction_head = disc_friction_100ft * (total_disc_length / 100.0)
            
            total_friction_head = suc_friction_head + disc_friction_head
            
            # 3. Velocities
            actual_id = engine.NOMINAL_TO_ACTUAL_ID[pipe_diameter]
            vel_fps, vel_warn, vel_msg = engine.calculate_velocity(flow_gpm, actual_id, is_suction=False)
            suc_vel_fps, suc_vel_warn, suc_vel_msg = engine.calculate_velocity(flow_gpm, actual_id, is_suction=True)
            
            # 4. Velocity Head
            vel_head = engine.calculate_velocity_head(vel_fps)
            
            # 5. TDH and BHP
            static_head = static_suction + static_discharge
            tdh = engine.calculate_tdh(static_head, total_friction_head, vel_head, shock_losses_ft=0.0)
            bhp = engine.calculate_brake_horsepower(flow_gpm, tdh, target_eff)
            
            # 6. Dynamic Suction Lift (for Cavitation warning)
            dynamic_suction_lift = static_suction + suc_friction_head + engine.calculate_velocity_head(suc_vel_fps)
            
            # Render Metrics using custom KPI cards
            m1, m2 = st.columns(2)
            with m1:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">{tdh:.2f} ft</div>
                    <div class="kpi-label">Total Dynamic Head (TDH)</div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">{suc_vel_fps:.2f} fps</div>
                    <div class="kpi-label">Suction Line Velocity</div>
                </div>
                """, unsafe_allow_html=True)
            with m2:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">{bhp:.2f} HP</div>
                    <div class="kpi-label">Brake Horsepower (BHP)</div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">{vel_fps:.2f} fps</div>
                    <div class="kpi-label">Discharge Line Velocity</div>
                </div>
                """, unsafe_allow_html=True)
                
            # Detailed Breakdown Table
            st.markdown("### 📋 Sizing Details & Breakdown")
            breakdown_df = pd.DataFrame({
                "Parameter": [
                    "Static Lift / Head",
                    "Straight Pipe Length",
                    "Fittings Equivalent Length",
                    "Total Hydraulic Length",
                    "Friction Head Loss",
                    "Velocity Head Loss"
                ],
                "Suction Side": [
                    f"{static_suction:.1f} ft",
                    f"{suction_len:.1f} ft",
                    f"{suc_eq_ells+suc_eq_gate+suc_eq_check:.1f} ft",
                    f"{total_suc_length:.1f} ft",
                    f"{suc_friction_head:.2f} ft",
                    f"{engine.calculate_velocity_head(suc_vel_fps):.3f} ft"
                ],
                "Discharge Side": [
                    f"{static_discharge:.1f} ft",
                    f"{discharge_len:.1f} ft",
                    f"{disc_eq_ells+disc_eq_gate+disc_eq_check:.1f} ft",
                    f"{total_disc_length:.1f} ft",
                    f"{disc_friction_head:.2f} ft",
                    f"{vel_head:.3f} ft"
                ]
            })
            st.table(breakdown_df)
            
            # Operating Cost Estimation Card
            motor_efficiency = 0.90 # standard industrial motor assumption
            power_kw = (bhp * 0.7457) / motor_efficiency
            hourly_cost = power_kw * tariff
            daily_cost = hourly_cost * 24.0
            
            st.info(
                f"📊 **Power & Cost Telemetry:**\n"
                f"- **Motor Power consumption:** `{power_kw:.2f} kW` (Assuming 90% motor efficiency)\n"
                f"- **Hourly Operating Cost:** `${hourly_cost:.2f}` (at ${tariff:.3f}/kW-hr)\n"
                f"- **Daily Operating Cost:** `${daily_cost:.2f}`"
            )

            # Cavitation Check
            st.markdown("### 🚨 Cavitation Safety Check")
            if dynamic_suction_lift >= 20.0:
                st.error(
                    f"**CAVITATION DANGER!** Dynamic suction lift is **{dynamic_suction_lift:.2f} ft**, "
                    f"breaching the critical **20-foot limit**.\n\n"
                    f"**Recommendations:**\n"
                    f"1. Reduce static suction lift (lower the pump centerline relative to sump level).\n"
                    f"2. Increase suction pipe diameter to reduce suction line friction losses.\n"
                    f"3. Reduce flow rate."
                )
            elif dynamic_suction_lift >= 18.0:
                st.warning(
                    f"**CAVITATION RISK WARNING!** Dynamic suction lift is **{dynamic_suction_lift:.2f} ft**, "
                    f"which is approaching the critical **20-foot cavitation barrier**.\n\n"
                    f"Consider enlarging the suction pipe diameter or reducing static lift."
                )
            else:
                st.success(
                    f"**Suction Lift Checked:** Dynamic suction lift is **{dynamic_suction_lift:.2f} ft**. "
                    f"Operating safely within standard limits (< 18.0 ft)."
                )
                
            # Velocity Warnings
            if suc_vel_warn:
                st.warning(f"⚠️ {suc_vel_msg}")
            if vel_warn:
                st.warning(f"⚠️ {vel_msg}")
                
        except Exception as err:
            st.error(f"Calculation Error: {err}")

# ----------------- TAB 2 CONTENT -----------------
with tab2:
    st.markdown("<h2 class='section-title'>🔄 Existing Pump Evaluation</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📥 Pump Performance & Pipe Geometry <span class="badge badge-input">Inputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # 1. Pump curve data editor
        st.markdown("##### Manufacturer Pump Performance Curve Coordinates")
        
        default_curve = pd.DataFrame({
            "Flow (GPM)": [0.0, 100.0, 200.0, 250.0, 300.0, 350.0, 400.0],
            "Head (ft)": [210.0, 200.0, 180.0, 165.0, 140.0, 100.0, 40.0],
            "Efficiency (%)": [0.0, 45.0, 75.0, 78.0, 70.0, 50.0, 20.0]
        })
        
        edited_curve = st.data_editor(
            default_curve,
            num_rows="dynamic",
            column_config={
                "Flow (GPM)": st.column_config.NumberColumn(min_value=0.0, step=10.0, format="%.1f"),
                "Head (ft)": st.column_config.NumberColumn(min_value=0.0, step=5.0, format="%.1f"),
                "Efficiency (%)": st.column_config.NumberColumn(min_value=0.0, max_value=100.0, step=1.0, format="%d%%")
            },
            key="pump_curve_editor"
        )
        
        # 2. Affinity laws speed scaling sliders
        st.markdown("##### 🔄 Centrifugal Pump Speed Adjustments")
        base_rpm = st.number_input("Base Curve Speed (RPM)", min_value=100.0, value=3450.0, step=50.0, help="Rotational speed at which the baseline curve is defined.")
        target_rpm = st.slider("Target Operational Speed (RPM)", min_value=1000.0, max_value=5000.0, value=3450.0, step=50.0, help="Adjust speed to scale performance via Affinity Laws.")
        
        # 3. Pipeline configuration under evaluation
        st.markdown("##### 📐 System Pipeline Geometry under Evaluation")
        eval_static = st.number_input("Sump Elevation Static Lift (ft)", min_value=0.0, value=80.0, step=5.0)
        eval_length = st.number_input("Equivalent Pipe Length (ft)", min_value=1.0, value=1000.0, step=50.0, help="Total straight length + fitting equivalents.")
        eval_diameter = st.selectbox(
            "Pipe Size under Evaluation",
            options=[2.0, 3.0, 4.0, 5.0, 6.0],
            index=3, # default 5" pipe
            format_func=lambda x: f"{x:.1f}\" Pipe",
            key="eval_diam_select"
        )

    with col2:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📤 Operational Operating Point <span class="badge badge-output">Outputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Clean and sort edited curve coordinates
        df_clean = edited_curve.dropna().sort_values(by="Flow (GPM)")
        
        if len(df_clean) < 2:
            st.error("Please enter at least two coordinates to describe the pump curve.")
        else:
            # Apply Affinity Laws to scale the baseline pump curve
            # Q2 = Q1 * (N2/N1)
            # H2 = H1 * (N2/N1)^2
            speed_ratio = target_rpm / base_rpm
            
            scaled_flows = df_clean["Flow (GPM)"].values * speed_ratio
            scaled_heads = df_clean["Head (ft)"].values * (speed_ratio ** 2)
            scaled_effs = df_clean["Efficiency (%)"].values # Efficiency is assumed constant at homologous points
            
            # Find system operating point intersection
            result = engine.find_operating_point(
                flow_curve=list(scaled_flows),
                head_curve=list(scaled_heads),
                efficiency_curve=list(scaled_effs),
                pipe_length_ft=eval_length,
                nominal_diameter=eval_diameter,
                static_head_ft=eval_static,
                c_factor=c_factor,
                shock_losses_ft=0.0
            )
            
            if result["status"] == "success":
                # Render operational metrics
                om1, om2 = st.columns(2)
                with om1:
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{result['flow_gpm']:.2f} GPM</div>
                        <div class="kpi-label">Operating Flow Rate</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{result['head_ft']:.2f} ft</div>
                        <div class="kpi-label">Operating TDH</div>
                    </div>
                    """, unsafe_allow_html=True)
                with om2:
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{result['efficiency']*100.0:.1f}%</div>
                        <div class="kpi-label">Operating Efficiency</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{result['bhp']:.2f} HP</div>
                        <div class="kpi-label">Driver Power (BHP)</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                st.success(f"✔️ **Status**: {result['message']}")
                
                # Show operating cost telemetry
                motor_efficiency = 0.90
                power_kw = (result['bhp'] * 0.7457) / motor_efficiency
                daily_cost = power_kw * tariff * 24.0
                st.info(
                    f"💵 **Operating Cost Details:**\n"
                    f"- Power Draw: `{power_kw:.2f} kW` (Assuming 90% motor efficiency)\n"
                    f"- Daily Energy cost: `${daily_cost:.2f}` (Continuous 24-hr operation)"
                )
                
            elif result["status"] == "out_of_bounds":
                st.warning(f"⚠️ **Warning**: {result['message']}")
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">{result['flow_gpm']:.1f} GPM</div>
                    <div class="kpi-label">Operating Flow (Max Curve Limit)</div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">{result['head_ft']:.1f} ft</div>
                    <div class="kpi-label">Operating TDH (Max Curve Limit)</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error(f"❌ **Error**: {result['message']}")
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">0.0 GPM</div>
                    <div class="kpi-label">Operating Flow Rate</div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-value">{eval_static:.1f} ft</div>
                    <div class="kpi-label">Operating TDH</div>
                </div>
                """, unsafe_allow_html=True)
                
            # Render System Curve vs. Pump Curve Plot
            st.markdown("### 📈 Pump Performance vs. System Curve Chart")
            
            # Generate plotting coordinates
            max_q_plot = max(100.0, max(scaled_flows))
            plot_flows = np.linspace(0.0, max_q_plot, 100)
            
            # Interpolated Pump Curve Head values
            plot_pump_head = []
            for q in plot_flows:
                if q <= scaled_flows[0]:
                    plot_pump_head.append(scaled_heads[0])
                elif q >= scaled_flows[-1]:
                    # Extrapolate to 0 head or clamp
                    plot_pump_head.append(max(0.0, scaled_heads[-1] - (q - scaled_flows[-1]) * (scaled_heads[-1] / (max_q_plot - scaled_flows[-1] + 1))))
                else:
                    for idx in range(len(scaled_flows) - 1):
                        if scaled_flows[idx] <= q <= scaled_flows[idx+1]:
                            q1, q2 = scaled_flows[idx], scaled_flows[idx+1]
                            h1, h2 = scaled_heads[idx], scaled_heads[idx+1]
                            plot_pump_head.append(h1 + (q - q1) * (h2 - h1) / (q2 - q1))
                            break
            
            # System Curve Head values
            plot_sys_head = []
            norm_diam = engine._normalize_diameter(eval_diameter)
            for q in plot_flows:
                if q <= 0:
                    plot_sys_head.append(eval_static)
                else:
                    try:
                        roughness_corr = (100.0 / c_factor) ** 1.85
                        loss_100 = engine.get_friction_loss_per_100ft(q, norm_diam) * roughness_corr
                        hf = loss_100 * (eval_length / 100.0)
                        vel, _, _ = engine.calculate_velocity(q, engine.NOMINAL_TO_ACTUAL_ID[norm_diam])
                        hv = engine.calculate_velocity_head(vel)
                        plot_sys_head.append(eval_static + hf + hv)
                    except:
                        plot_sys_head.append(eval_static)
            
            # Plot DataFrame
            plot_df = pd.DataFrame({
                "Flow (GPM)": plot_flows,
                "Scaled Pump Curve": plot_pump_head,
                "System Requirements": plot_sys_head
            }).set_index("Flow (GPM)")
            
            st.line_chart(plot_df, y=["Scaled Pump Curve", "System Requirements"])

# ----------------- TAB 3 CONTENT -----------------
with tab3:
    st.markdown("<h2 class='section-title'>📐 Pipe Diameter Optimizer</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📥 Optimization Constraints <span class="badge badge-input">Inputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        opt_flow = st.number_input("Design Flow Rate (GPM)", min_value=1.0, value=150.0, step=10.0, key="opt_flow_input")
        opt_length = st.number_input("Total Pipeline Length (ft)", min_value=1.0, value=1000.0, step=50.0, key="opt_len_input")
        opt_daily_hours = st.slider("Estimated Daily Pumping Hours", min_value=1.0, max_value=24.0, value=12.0, step=1.0)
        
        st.markdown("##### Pipe Inventory selection")
        selected_sizes = st.multiselect(
            "Compare Commercial Nominal Diameters",
            options=[2.0, 3.0, 4.0, 5.0, 6.0],
            default=[2.0, 3.0, 4.0, 5.0, 6.0],
            format_func=lambda x: f"{x:.1f}\" Pipe"
        )
        
        opt_pump_eff = st.slider("Standard Pump Efficiency (%)", min_value=10, max_value=99, value=75, step=1, key="opt_eff_slider") / 100.0

    with col2:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📤 Economic Diameter Analysis <span class="badge badge-output">Outputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        if not selected_sizes:
            st.warning("Please select at least one pipe diameter to perform the comparison analysis.")
        else:
            try:
                # Run optimization function
                comparison_data = engine.optimize_pipe_diameters(
                    flow_gpm=opt_flow,
                    length_ft=opt_length,
                    daily_hours=opt_daily_hours,
                    diameters_list=selected_sizes,
                    c_factor=c_factor,
                    tariff=tariff,
                    pump_eff=opt_pump_eff,
                    motor_eff=0.90
                )
                
                # Format comparison data to pandas DataFrame for display
                rows = []
                for rec in comparison_data:
                    rows.append({
                        "Nominal Size": f"{rec['nominal_diameter']:.1f}\"",
                        "Discharge Vel (fps)": f"{rec['velocity_fps']:.2f}",
                        "Suction Vel (fps)": f"{rec['suction_velocity_fps']:.2f}",
                        "Friction Loss / 100ft (ft)": f"{rec['friction_loss_per_100ft']:.2f}",
                        "Total Friction Head (ft)": f"{rec['total_friction_head_ft']:.2f}",
                        "BHP (Friction Only)": f"{rec['bhp_friction']:.2f} HP",
                        "Annual Energy (kWh)": f"{rec['annual_energy_kwh']:,.1f} kWh",
                        "Annual Operating Cost": f"${rec['annual_operating_cost']:,.2f}",
                        "Velocity Limits": "PASS" if rec['status'] == "PASS" else "FAIL (HIGH VELOCITY)"
                    })
                    
                df_comparison = pd.DataFrame(rows)
                
                # Render results table
                st.dataframe(
                    df_comparison,
                    use_container_width=True,
                    column_config={
                        "Annual Operating Cost": st.column_config.TextColumn(help="Estimated cost to overcome pipeline friction annually."),
                        "Velocity Limits": st.column_config.TextColumn(help="Suction must be <= 8.0 fps. Discharge must be <= 15.0 fps.")
                    }
                )
                
                # Display best economic selection (lowest cost that PASSES safety limits)
                passing_recs = [r for r in comparison_data if r["status"] == "PASS"]
                
                if passing_recs:
                    best_rec = min(passing_recs, key=lambda x: x["annual_operating_cost"])
                    st.success(
                        f"🏆 **Recommended Economic Pipe Diameter**: **{best_rec['nominal_diameter']:.1f}\" Pipe**\n\n"
                        f"- Lowest friction operating cost among safety-compliant sizes: **${best_rec['annual_operating_cost']:,.2f}/year**.\n"
                        f"- Suction Velocity: `{best_rec['suction_velocity_fps']:.2f} fps` (Limit: 8 fps)\n"
                        f"- Discharge Velocity: `{best_rec['velocity_fps']:.2f} fps` (Limit: 15 fps)"
                    )
                else:
                    st.error(
                        "🚨 **No passing sizes found!** All selected pipe sizes fail fluid velocity safety limits. "
                        "Consider enlarging the diameters compared or reducing design flow rate."
                    )
                    
            except Exception as opt_err:
                st.error(f"Optimization Error: {opt_err}")

# ----------------- TAB 4 CONTENT -----------------
with tab4:
    st.markdown("<h2 class='section-title'>🚨 Emergency Mine Drainage (Horizontal Slices)</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📥 Flood Volumes & Pump Configuration <span class="badge badge-input">Inputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Slices geometric intervals
        st.markdown("##### Mine Geometry (Horizontal Slices from Top to Bottom)")
        default_intervals = pd.DataFrame({
            "Slice Height (ft)": [100.0, 100.0, 75.0],
            "Cross-Sectional Area (sq ft)": [10000.0, 5000.0, 380.0]
        })
        edited_intervals = st.data_editor(
            default_intervals,
            num_rows="dynamic",
            column_config={
                "Slice Height (ft)": st.column_config.NumberColumn(min_value=0.0, step=10.0),
                "Cross-Sectional Area (sq ft)": st.column_config.NumberColumn(min_value=0.0, step=100.0)
            }
        )
        
        # Flooding and system parameters
        inflow = st.number_input("Ground Water Inflow Rate (GPM)", min_value=0.0, value=100.0, step=10.0, help="Continuous geological inflow water entering the mine.")
        initial_collar_depth = st.number_input("Water Level Initial Depth from Surface (ft)", min_value=0.0, value=25.0, step=5.0, help="Distance from surface collar down to the starting flooded level.")
        
        # Pump fleet toggle
        st.markdown("##### ⚙️ Pump Fleet Array Configuration")
        fleet_mode = st.radio("Pump Arrangement", options=["Single Pump (1 Stage)", "Multi-Stage Series Pump Stacking"])
        
        if fleet_mode == "Single Pump (1 Stage)":
            num_stages_input = 1
        else:
            num_stages_input = st.slider("Number of Pumps/Stages in Series", min_value=1, max_value=15, value=3, step=1, help="Stacked pumps add heads arithmetically to bypass high heads.")
            
        # Pipeline Configuration for drainage
        st.markdown("##### 📐 Drainage Pipeline Specifications")
        drain_pipe_length = st.number_input("Drainage Pipeline Length (ft)", min_value=1.0, value=1000.0, step=50.0)
        drain_pipe_diameter = st.selectbox(
            "Drainage Pipeline Diameter",
            options=[2.0, 3.0, 4.0, 5.0, 6.0],
            index=3, # default 5" pipe
            key="drain_diam_select"
        )

    with col2:
        st.markdown(
            """
            <div class="card">
                <div class="card-title">
                    📤 Dewatering & Drawdown Analysis <span class="badge badge-output">Outputs</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Retrieve the baseline pump curve from Tab 2
        # Fallback to default if not modified
        baseline_flows = default_curve["Flow (GPM)"].values
        baseline_heads = default_curve["Head (ft)"].values
        baseline_effs = default_curve["Efficiency (%)"].values
        
        if "pump_curve_editor" in st.session_state:
            try:
                df_editor = st.session_state["pump_curve_editor"].dropna().sort_values(by="Flow (GPM)")
                if len(df_editor) >= 2:
                    baseline_flows = df_editor["Flow (GPM)"].values
                    baseline_heads = df_editor["Head (ft)"].values
                    baseline_effs = df_editor["Efficiency (%)"].values
            except Exception as e:
                pass # Use default curve
                
        # Clean intervals
        clean_ints = []
        for _, r in edited_intervals.dropna().iterrows():
            clean_ints.append({
                "height_ft": r["Slice Height (ft)"],
                "area_sqft": r["Cross-Sectional Area (sq ft)"]
            })
            
        if not clean_ints:
            st.warning("Please define at least one horizontal interval slice to perform the dewatering calculations.")
        else:
            # Run Method of Horizontal Slices solver
            res = engine.solve_horizontal_slices_dewatering(
                intervals=clean_ints,
                inflow_gpm=inflow,
                pump_curve_flow=list(baseline_flows),
                pump_curve_head=list(baseline_heads),
                pump_curve_eff=list(baseline_effs),
                num_stages=num_stages_input,
                pipe_length_ft=drain_pipe_length,
                nominal_diameter=drain_pipe_diameter,
                c_factor=c_factor,
                tariff=tariff,
                motor_eff=0.90,
                initial_depth_ft=initial_collar_depth
            )
            
            if res["status"] == "error":
                st.error(f"❌ **Dewatering Solver Halted!**\n\n{res['message']}")
            else:
                # Render summary metrics using custom KPI cards
                dm1, dm2 = st.columns(2)
                with dm1:
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{res['total_time_hours']:.1f} Hours</div>
                        <div class="kpi-label">Total Dewatering Time</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{res['total_volume_gal']:,.0f} gal</div>
                        <div class="kpi-label">Total Water Drained</div>
                    </div>
                    """, unsafe_allow_html=True)
                with dm2:
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">{res['representative_gpm']:.2f} GPM</div>
                        <div class="kpi-label">Representative System Flow</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-value">${res['total_cost']:,.2f}</div>
                        <div class="kpi-label">Dewatering Operating Cost</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                st.success("✔️ **Method of Horizontal Slices solver completed successfully!**")
                
                # Detailed interval breakdown table
                st.markdown("### 📋 Dewatering Interval Slices Breakdown")
                breakdown_rows = []
                for det in res["interval_details"]:
                    breakdown_rows.append({
                        "Slice": f"Slice {det['interval_idx']}",
                        "Static Head (ft)": f"{det['static_head_ft']:.1f}",
                        "Water Vol (gal)": f"{det['volume_gal']:,.0f}",
                        "Avg Flow (GPM)": f"{det['flow_gpm']:.1f}",
                        "Avg Head (ft)": f"{det['head_ft']:.1f}",
                        "Avg Efficiency": f"{det['efficiency']*100.0:.1f}%",
                        "Time (Hours)": f"{det['time_hours']:.2f} hrs",
                        "Operating Cost": f"${det['cost']:.2f}"
                    })
                df_breakdown = pd.DataFrame(breakdown_rows)
                st.dataframe(df_breakdown, use_container_width=True)
                
                # Drawdown Curve Plot (Water Level Depth vs. Pumping Time)
                st.markdown("### 📉 Dewatering Drawdown Curve (Water Level Depth vs. Time)")
                drawdown_data = res["drawdown_curve"]
                
                df_drawdown = pd.DataFrame(drawdown_data, columns=["Pumping Time (Hours)", "Water Level Depth (ft)"]).set_index("Pumping Time (Hours)")
                
                st.line_chart(df_drawdown)
