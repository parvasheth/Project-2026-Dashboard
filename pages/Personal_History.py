import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime
import numpy as np
from utils import load_wellness_data, load_intraday_data, load_data

st.set_page_config(page_title="Personal History | Project 2026", page_icon="🧘", layout="wide")

# --- Grafana Dark Theme with Neon Accents ---
st.markdown("""
    <style>
    h1, h2, h3, h4, h5 { font-family: 'Inter', sans-serif; }
    .stMetric { background-color: #181b1f; padding: 10px; border-radius: 4px; border-left: 3px solid #73bf69; }
    .block-container { padding-top: 1rem; padding-bottom: 3rem; }
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)
st.title("🧘 Personal History")

# --- Data Loading ---
df_daily = load_wellness_data()
df_intra = load_intraday_data()
df_activ = load_data() # For Activity Timeline

from utils import render_sticky_nav
render_sticky_nav("Personal_History")

# --- Data Loading ---

# --- Row 1: KPI Tiles (Big Number + Delta) ---
# Calculate Deltas (Today vs Yesterday)
today = df_daily.iloc[-1]
yesterday = df_daily.iloc[-2] if len(df_daily) > 1 else today

c1, c2, c3, c4, c5, c6 = st.columns(6)

def kpi_card(col, label, value, delta, color="#73bf69"):
    with col:
        st.metric(label=label, value=value, delta=delta)
        # Custom CSS for color injection could go here, but St.metric is sufficient for now

kpi_card(c1, "Steps", f"{today.get('Steps',0):,.0f}", f"{today.get('Steps',0)-yesterday.get('Steps',0):,.0f}")
kpi_card(c2, "Act. Cal", f"{today.get('ActiveKilocalories',0):,.0f}", f"{today.get('ActiveKilocalories',0)-yesterday.get('ActiveKilocalories',0):,.0f}")
kpi_card(c3, "Sleep Score", f"{today.get('Sleep_Score',0):.0f}", f"{today.get('Sleep_Score',0)-yesterday.get('Sleep_Score',0):.0f}")
kpi_card(c4, "Body Bat.", f"{today.get('BodyBattery_Max',0):.0f} / {today.get('BodyBattery_Min',0):.0f}", None)
kpi_card(c5, "Stress", f"{today.get('Stress_Avg',0):.0f}", f"{today.get('Stress_Avg',0)-yesterday.get('Stress_Avg',0):.0f}", color="#f2cc0c")
kpi_card(c6, "RHR", f"{today.get('RHR',0):.0f}", f"{today.get('RHR',0)-yesterday.get('RHR',0):.0f}")

st.markdown("<br>", unsafe_allow_html=True)

# --- Row 2: 24h Time-Series High Resolution ---
st.markdown("### 🔍 24-Hour Intraday Telemetry")
if not df_intra.empty:
    # Filter Last 24h
    latest_ts = df_intra['Timestamp'].max()
    start_24h = latest_ts - datetime.timedelta(hours=24)
    df_24h = df_intra[df_intra['Timestamp'] >= start_24h]
    
    vis1, vis2 = st.columns([1, 1], gap="large")
    
    with vis1:
        # Chart 1: Heart Rate + Stress Overlay
        df_hr = df_24h[df_24h['Type'] == 'HeartRate']
        df_stress = df_24h[df_24h['Type'] == 'Stress']
        
        fig_dual = go.Figure()
        
        # Stress (Area)
        if not df_stress.empty:
             fig_dual.add_trace(go.Scatter(
                x=df_stress['Timestamp'], y=df_stress['Value'],
                mode='lines', name='Stress Level',
                fill='tozeroy', line=dict(width=0),
                marker=dict(color='rgba(255, 165, 0, 0.3)'),
                yaxis='y2', hoverinfo='x+y'
             ))
             
        # HR (Line) - Red
        if not df_hr.empty:
            fig_dual.add_trace(go.Scatter(
                x=df_hr['Timestamp'], y=df_hr['Value'],
                mode='lines', name='Heart Rate',
                line=dict(color='#FF4560', width=2),
                hoverinfo='x+y'
            ))
            
        fig_dual.update_layout(
            template="plotly_dark", height=380,
            title=dict(text="Heart Rate & Stress Overlay", font=dict(size=18, color="#e0e0e0")),
            xaxis=dict(showgrid=False, title=""),
            yaxis=dict(title="Heart Rate (bpm)", showgrid=True, gridcolor='rgba(128,128,128,0.1)', range=[40, 200]),
            yaxis2=dict(title="Stress (0-100)", overlaying='y', side='right', range=[0, 100], showgrid=False),
            margin=dict(t=50, l=10, r=10, b=30),
            legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center"),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_dual, use_container_width=True)
        
    with vis2:
        # Chart 2: Body Battery & Respiration
        df_bb = df_24h[df_24h['Type'] == 'BodyBattery']
        df_br = df_24h[df_24h['Type'] == 'Respiration']
        
        fig_br = go.Figure()
        if not df_bb.empty:
            fig_br.add_trace(go.Scatter(
                x=df_bb['Timestamp'], y=df_bb['Value'],
                name='Body Battery', mode='lines',
                line=dict(color='#00E396', width=2.5),
                fill='tozeroy', fillcolor='rgba(0, 227, 150, 0.15)',
                hoverinfo='x+y'
            ))
        if not df_br.empty:
            fig_br.add_trace(go.Scatter(
                x=df_br['Timestamp'], y=df_br['Value'],
                name='Respiration (BrPM)', mode='lines',
                line=dict(color='#008FFB', width=1.5, dash='dot'),
                yaxis='y2', hoverinfo='x+y'
            ))
            
        fig_br.update_layout(
             template="plotly_dark", height=380,
             title=dict(text="Energy Drain & Recovery (Body Battery)", font=dict(size=18, color="#e0e0e0")),
             xaxis=dict(showgrid=False, title=""),
             yaxis=dict(range=[0, 100], title="Body Battery (%)", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
             yaxis2=dict(overlaying='y', side='right', title="Resp Rate (BrPM)", showgrid=False, range=[10, 25]),
             margin=dict(t=50, l=10, r=10, b=30),
             legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center"),
             paper_bgcolor='rgba(0,0,0,0)',
             plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_br, use_container_width=True)

# --- Row 3: Heatmaps (Steps & Sleep) ---
st.markdown("### 🧱 Intensity & Consistency")
crow1, crow2 = st.columns(2)

with crow1: # Steps Heatmap
    if not df_intra.empty:
        df_steps_i = df_intra[df_intra['Type'] == 'Steps'].copy()
        if not df_steps_i.empty:
            df_steps_i['Hour'] = df_steps_i['Timestamp'].dt.hour
            df_steps_i['DateStr'] = df_steps_i['Timestamp'].dt.date
            pivot = df_steps_i.pivot_table(index='DateStr', columns='Hour', values='Value', aggfunc='sum').fillna(0)
            pivot = pivot.reindex(columns=range(24), fill_value=0)
            
            # Custom Dark-to-Neon Green scale
            custom_scale = [
                [0, '#0e1117'],
                [0.1, '#0e2a17'],
                [0.5, '#00b34a'],
                [1, '#00E396']
            ]
            hour_labels = [
                "12am" if h == 0 else ("12pm" if h == 12 else (f"{h}am" if h < 12 else f"{h-12}pm"))
                for h in range(24)
            ]
            
            fig_heat = go.Figure(go.Heatmap(
                z=pivot.values, x=list(range(24)), y=[str(d) for d in pivot.index],
                colorscale=custom_scale, showscale=False,
                xgap=2, ygap=2, hoverongaps=False,
                customdata=[[hour_labels[h] for h in range(24)] for _ in range(len(pivot.index))],
                hovertemplate="Day: %{y}<br>Time: %{customdata}<br>Steps: %{z:,.0f}<extra></extra>"
            ))
            fig_heat.update_layout(
                title=dict(text="Intraday Step Density (Local Time)", font=dict(size=18, color="#e0e0e0")),
                template="plotly_dark", height=380,
                xaxis=dict(
                    title="Hour of Day (AZ Time)",
                    tickvals=[0, 3, 6, 9, 12, 15, 18, 21],
                    ticktext=["12am", "3am", "6am", "9am", "12pm", "3pm", "6pm", "9pm"],
                    showgrid=False
                ),
                yaxis=dict(title="", autorange="reversed", showgrid=False, type='category'),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(t=50, l=10, r=10, b=30)
            )
            st.plotly_chart(fig_heat, use_container_width=True)
            
with crow2: # Sleep Architecture Timeline (Single Night)
    df_sleep_i = df_intra[df_intra['Type'] == 'SleepStage'].copy() if not df_intra.empty else pd.DataFrame()
    if not df_sleep_i.empty:
        stage_map = {0: "Deep", 1: "Light", 2: "REM", 3: "Awake"}
        color_map = {"Awake": "#FF4560", "REM": "#775DD0", "Light": "#00E396", "Deep": "#008FFB"}
        df_sleep_i['Stage'] = df_sleep_i['Value'].round().astype('Int64').map(stage_map).fillna("Light")
        df_sleep_i['Night'] = df_sleep_i['Date'].dt.date
        nights = sorted(df_sleep_i['Night'].dropna().unique(), reverse=True)
        
        selected_night = st.pills(
            "Select Night",
            nights,
            default=nights[0],
            format_func=lambda d: d.strftime("%b %d"),
            label_visibility="collapsed",
            key="sleep_night_pill"
        ) if len(nights) > 1 else nights[0]
        if selected_night is None:
            selected_night = nights[0]

        df_night = df_sleep_i[df_sleep_i['Night'] == selected_night].copy()
        df_night['Minutes'] = ((df_night['EndTimestamp'] - df_night['Timestamp']).dt.total_seconds() / 60).round(0).astype(int)
        df_night['Window'] = df_night['Timestamp'].dt.strftime('%I:%M %p') + " – " + df_night['EndTimestamp'].dt.strftime('%I:%M %p')

        fig_gantt = px.timeline(
            df_night, x_start="Timestamp", x_end="EndTimestamp", y="Stage",
            color="Stage", color_discrete_map=color_map,
            category_orders={"Stage": ["Awake", "REM", "Light", "Deep"]},
            custom_data=["Window", "Minutes"]
        )
        fig_gantt.update_traces(
            hovertemplate="<b>%{y}</b><br>%{customdata[0]}<br>Duration: %{customdata[1]} min<extra></extra>"
        )
        fig_gantt.update_yaxes(title="")
        fig_gantt.update_xaxes(title="Time (Local)", tickformat="%I:%M %p")
        fig_gantt.update_layout(
            template="plotly_dark", height=340, 
            title=dict(text=f"Sleep Architecture ({selected_night.strftime('%b %d')})", font=dict(size=18, color="#e0e0e0")),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=50, l=10, r=10, b=30),
            legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center", title="")
        )
        st.plotly_chart(fig_gantt, use_container_width=True)

        stage_mins = df_night.groupby('Stage')['Minutes'].sum().to_dict()
        def _fmt_m(m):
            return f"{int(m//60)}h {int(m%60)}m" if m >= 60 else f"{int(m)}m"
        st.caption(
            f"Deep: {_fmt_m(stage_mins.get('Deep', 0))} • "
            f"Light: {_fmt_m(stage_mins.get('Light', 0))} • "
            f"REM: {_fmt_m(stage_mins.get('REM', 0))} • "
            f"Awake: {_fmt_m(stage_mins.get('Awake', 0))}"
        )

# --- Row 4: Performance ---
st.markdown("### 🏃 Performance Trends")
p1, p2 = st.columns([2, 1], gap="large")

with p1: # Recent Activities Breakdown
     if not df_activ.empty:
         activ_recent = df_activ.sort_values("Date").tail(15).copy()
         activ_recent['ShortType'] = activ_recent['NormalizedType'].str.replace('_', ' ').str.title()
         activ_recent['Label'] = activ_recent['Date'].dt.strftime('%b %d') + " · " + activ_recent['ShortType'].str.split().str[0]
         # Disambiguate same-day activities cleanly
         counts = activ_recent.groupby('Label').cumcount()
         activ_recent['Label'] = activ_recent.apply(
             lambda r: f"{r['Label']} #{counts[r.name]+1}" if (activ_recent['Label'] == r['Label']).sum() > 1 else r['Label'],
             axis=1
         )
         activ_recent['BarText'] = activ_recent.apply(
             lambda r: f"{r['Distance (km)']:.1f} km" if r['Distance (km)'] > 0 else f"{int(r['Duration (min)'])}m",
             axis=1
         )
         activ_recent['DateFmt'] = activ_recent['Date'].dt.strftime('%b %d, %Y %I:%M %p')
         
         type_colors = {
             "running": "#00E396",
             "trail_running": "#00b34a",
             "treadmill_running": "#26A69A",
             "strength_training": "#775DD0",
             "walking": "#008FFB",
             "hiking": "#00E5FF",
         }
         fig_act = px.bar(
             activ_recent,
             x="Label",
             y="Duration (min)",
             color="NormalizedType",
             text="BarText",
             height=350,
             color_discrete_map=type_colors,
             custom_data=["DateFmt", "ShortType", "Duration (min)", "Distance (km)", "Avg HR"]
         )
         fig_act.update_traces(
             textposition="outside",
             hovertemplate=(
                 "<b>%{customdata[1]}</b><br>"
                 "%{customdata[0]}<br>"
                 "Duration: %{customdata[2]:.0f} min<br>"
                 "Distance: %{customdata[3]:.2f} km<br>"
                 "Avg HR: %{customdata[4]:.0f} bpm<extra></extra>"
             )
         )
         fig_act.update_layout(
             title=dict(text="Recent 15 Activities (Duration & Distance)", font=dict(size=18, color="#e0e0e0")),
             template="plotly_dark",
             legend=dict(orientation="h", y=1.12, x=0.5, xanchor="center", title=""),
             yaxis=dict(title="Duration (min)", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
             xaxis=dict(title="", tickangle=-30),
             paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
             margin=dict(t=60, l=10, r=10, b=10)
         )
         st.plotly_chart(fig_act, use_container_width=True)

with p2: # Daily Steps Trend
    fig_tr = px.bar(df_daily.tail(30), x='Date', y='Steps')
    fig_tr.update_traces(
        marker_color='#00E396', marker_line_width=0, opacity=0.8,
        hovertemplate="Date: %{x}<br>Steps: %{y:,.0f}<extra></extra>"
    )
    fig_tr.update_layout(
        title=dict(text="30-Day Step Trend", font=dict(size=18, color="#e0e0e0")),
        template="plotly_dark", height=350, coloraxis_showscale=False,
        yaxis=dict(title="Total Steps", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
        xaxis=dict(title=""),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(t=50, l=10, r=10, b=10)
    )
    st.plotly_chart(fig_tr, use_container_width=True)

# --- Row 5: Long-Term Stats ---
st.markdown("### ⚖️ Long Term Stats")
l1, l2 = st.columns(2, gap="large")

with l1:
    df_vo2 = df_daily[df_daily['VO2Max'] > 0].copy() if 'VO2Max' in df_daily.columns else pd.DataFrame()
    if not df_vo2.empty:
        fig_vo2 = px.line(df_vo2, x='Date', y='VO2Max', markers=True)
        fig_vo2.update_traces(
            line_color="#775DD0", marker=dict(size=6, color="#775DD0", line=dict(width=2, color="#0b0c0e")),
            hovertemplate="Date: %{x}<br>VO2 Max: %{y:.1f}<extra></extra>"
        )
        fig_vo2.update_layout(
            title=dict(text="VO2 Max Trend", font=dict(size=18, color="#e0e0e0")),
            template="plotly_dark", height=320,
            yaxis=dict(title="VO2 Max", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            xaxis=dict(title=""),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=50, l=10, r=10, b=10)
        )
        st.plotly_chart(fig_vo2, use_container_width=True)
    else:
        st.info("No non-zero VO2 Max readings recorded yet.")

with l2:
    if 'HRV_ms' in df_daily.columns:
        df_hrv = df_daily.copy()
        df_hrv['HRV_ms'] = df_hrv['HRV_ms'].where(df_hrv['HRV_ms'] > 0)
        fig_hrv = px.line(df_hrv, x='Date', y='HRV_ms', markers=True)
        fig_hrv.update_traces(
            connectgaps=False,
            line_color="#008FFB", marker=dict(size=6, color="#008FFB", line=dict(width=2, color="#0b0c0e")),
            hovertemplate="Date: %{x}<br>HRV: %{y:.0f} ms<extra></extra>"
        )
        fig_hrv.update_layout(
            title=dict(text="HRV Status (ms)", font=dict(size=18, color="#e0e0e0")),
            template="plotly_dark", height=320,
            yaxis=dict(title="Average HRV (ms)", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            xaxis=dict(title=""),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=50, l=10, r=10, b=10)
        )
        st.plotly_chart(fig_hrv, use_container_width=True)
