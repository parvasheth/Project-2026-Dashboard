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

# --- Row 2: 24h Time-Series High Resolution (4 Separate Charts) ---
st.markdown("### 🔍 24-Hour Intraday Telemetry")
if not df_intra.empty:
    latest_ts = df_intra['Timestamp'].max()
    start_24h = latest_ts - datetime.timedelta(hours=24)
    df_24h = df_intra[df_intra['Timestamp'] >= start_24h]

    r2_c1, r2_c2 = st.columns(2, gap="large")
    with r2_c1:
        df_hr = df_24h[df_24h['Type'] == 'HeartRate']
        fig_hr = go.Figure()
        if not df_hr.empty:
            fig_hr.add_trace(go.Scatter(
                x=df_hr['Timestamp'], y=df_hr['Value'],
                mode='lines', name='Heart Rate',
                line=dict(color='#FF4560', width=2),
                hovertemplate="%{x|%I:%M %p}<br>HR: %{y:.0f} bpm<extra></extra>"
            ))
        fig_hr.update_layout(
            template="plotly_dark", height=300,
            title=dict(text="24h Heart Rate", font=dict(size=18, color="#e0e0e0")),
            xaxis=dict(showgrid=False, title="", tickformat="%I %p"),
            yaxis=dict(title="Heart Rate (bpm)", showgrid=True, gridcolor='rgba(128,128,128,0.1)', range=[40, 200]),
            margin=dict(t=45, l=10, r=10, b=20), showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_hr, use_container_width=True)
        if not df_hr.empty:
            st.caption(f"Insight: 24h HR ranged {df_hr['Value'].min():.0f}–{df_hr['Value'].max():.0f} bpm (avg {df_hr['Value'].mean():.0f} bpm).")
        else:
            st.caption("Insight: No 24h heart rate samples available.")

    with r2_c2:
        df_stress = df_24h[df_24h['Type'] == 'Stress']
        fig_st = go.Figure()
        if not df_stress.empty:
            fig_st.add_trace(go.Scatter(
                x=df_stress['Timestamp'], y=df_stress['Value'],
                mode='lines', name='Stress Level',
                fill='tozeroy', line=dict(color='#FFA500', width=1.8),
                fillcolor='rgba(255, 165, 0, 0.25)',
                hovertemplate="%{x|%I:%M %p}<br>Stress: %{y:.0f}/100<extra></extra>"
            ))
        fig_st.update_layout(
            template="plotly_dark", height=300,
            title=dict(text="24h Stress Level", font=dict(size=18, color="#e0e0e0")),
            xaxis=dict(showgrid=False, title="", tickformat="%I %p"),
            yaxis=dict(title="Stress (0-100)", range=[0, 100], showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            margin=dict(t=45, l=10, r=10, b=20), showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_st, use_container_width=True)
        if not df_stress.empty:
            avg_s = df_stress['Value'].mean()
            peak_row = df_stress.loc[df_stress['Value'].idxmax()]
            s_state = "low" if avg_s < 26 else ("moderate" if avg_s < 51 else "elevated")
            st.caption(f"Insight: {s_state.capitalize()} avg stress ({avg_s:.0f}/100), peaking at {peak_row['Value']:.0f} around {peak_row['Timestamp'].strftime('%I:%M %p')}.")
        else:
            st.caption("Insight: No 24h stress samples available.")

    r2_c3, r2_c4 = st.columns(2, gap="large")
    with r2_c3:
        df_bb = df_24h[df_24h['Type'] == 'BodyBattery']
        fig_bb = go.Figure()
        if not df_bb.empty:
            fig_bb.add_trace(go.Scatter(
                x=df_bb['Timestamp'], y=df_bb['Value'],
                name='Body Battery', mode='lines',
                line=dict(color='#00E396', width=2.5),
                fill='tozeroy', fillcolor='rgba(0, 227, 150, 0.18)',
                hovertemplate="%{x|%I:%M %p}<br>Body Battery: %{y:.0f}%<extra></extra>"
            ))
        fig_bb.update_layout(
            template="plotly_dark", height=300,
            title=dict(text="24h Body Battery", font=dict(size=18, color="#e0e0e0")),
            xaxis=dict(showgrid=False, title="", tickformat="%I %p"),
            yaxis=dict(range=[0, 100], title="Body Battery (%)", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            margin=dict(t=45, l=10, r=10, b=20), showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_bb, use_container_width=True)
        if not df_bb.empty:
            bb_sorted = df_bb.sort_values('Timestamp')
            curr_bb = bb_sorted['Value'].iloc[-1]
            net_bb = curr_bb - bb_sorted['Value'].iloc[0]
            st.caption(f"Insight: Latest Body Battery at {curr_bb:.0f}% (range {df_bb['Value'].min():.0f}%–{df_bb['Value'].max():.0f}%, net {net_bb:+.0f}% over 24h).")
        else:
            st.caption("Insight: No 24h Body Battery samples available.")

    with r2_c4:
        df_br = df_24h[df_24h['Type'] == 'Respiration']
        fig_br = go.Figure()
        if not df_br.empty:
            fig_br.add_trace(go.Scatter(
                x=df_br['Timestamp'], y=df_br['Value'],
                name='Respiration (BrPM)', mode='lines',
                line=dict(color='#008FFB', width=2),
                hovertemplate="%{x|%I:%M %p}<br>Resp: %{y:.1f} BrPM<extra></extra>"
            ))
        fig_br.update_layout(
            template="plotly_dark", height=300,
            title=dict(text="24h Respiration Rate", font=dict(size=18, color="#e0e0e0")),
            xaxis=dict(showgrid=False, title="", tickformat="%I %p"),
            yaxis=dict(title="Resp Rate (BrPM)", showgrid=True, gridcolor='rgba(128,128,128,0.1)', range=[10, 25]),
            margin=dict(t=45, l=10, r=10, b=20), showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_br, use_container_width=True)
        if not df_br.empty:
            st.caption(f"Insight: Steady breathing at avg {df_br['Value'].mean():.1f} BrPM (range {df_br['Value'].min():.0f}–{df_br['Value'].max():.0f} BrPM).")
        else:
            st.caption("Insight: No 24h respiration samples available.")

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
            hourly_totals = pivot.sum(axis=0)
            peak_h = int(hourly_totals.idxmax())
            st.caption(f"Insight: Peak movement window is {hour_labels[peak_h]} ({hourly_totals[peak_h]:,.0f} total steps across {len(pivot.index)} days).")
            
with crow2: # Sleep Architecture Timeline (4 Nights, 1 Row per Night)
    df_sleep_i = df_intra[df_intra['Type'] == 'SleepStage'].copy() if not df_intra.empty else pd.DataFrame()
    if not df_sleep_i.empty:
        stage_map = {0: "Deep", 1: "Light", 2: "REM", 3: "Awake"}
        color_map = {"Awake": "#FF4560", "REM": "#775DD0", "Light": "#00E396", "Deep": "#008FFB"}
        df_sleep_i['Stage'] = df_sleep_i['Value'].round().astype('Int64').map(stage_map).fillna("Light")
        df_sleep_i['Night'] = df_sleep_i['Date'].dt.date
        nights = sorted(df_sleep_i['Night'].dropna().unique(), reverse=True)[:4]
        df_nights = df_sleep_i[df_sleep_i['Night'].isin(nights)].copy()

        # Align all nights onto a common reference night (2000-01-01 PM -> 2000-01-02 AM)
        ref_date = datetime.date(2000, 1, 2)
        day_shifts = df_nights['Night'].apply(lambda d: pd.Timedelta(days=(d - ref_date).days))
        df_nights['PlotStart'] = df_nights['Timestamp'] - day_shifts
        df_nights['PlotEnd'] = df_nights['EndTimestamp'] - day_shifts
        df_nights['NightLabel'] = df_nights['Night'].apply(lambda d: d.strftime("%b %d"))
        df_nights['Minutes'] = ((df_nights['EndTimestamp'] - df_nights['Timestamp']).dt.total_seconds() / 60).round(0).astype(int)
        df_nights['Window'] = df_nights['Timestamp'].dt.strftime('%I:%M %p') + " – " + df_nights['EndTimestamp'].dt.strftime('%I:%M %p')
        ordered_labels = [d.strftime("%b %d") for d in nights]

        fig_gantt = px.timeline(
            df_nights, x_start="PlotStart", x_end="PlotEnd", y="NightLabel",
            color="Stage", color_discrete_map=color_map,
            category_orders={"NightLabel": ordered_labels, "Stage": ["Deep", "Light", "REM", "Awake"]},
            custom_data=["Stage", "Window", "Minutes"]
        )
        fig_gantt.update_traces(
            hovertemplate="<b>%{y} • %{customdata[0]}</b><br>%{customdata[1]}<br>Duration: %{customdata[2]} min<extra></extra>"
        )
        fig_gantt.update_yaxes(title="")
        fig_gantt.update_xaxes(title="Time of Night (Local)", tickformat="%I:%M %p")
        fig_gantt.update_layout(
            template="plotly_dark", height=380,
            title=dict(text="Sleep Architecture (Last 4 Nights)", font=dict(size=18, color="#e0e0e0")),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=50, l=10, r=10, b=30),
            legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center", title="")
        )
        st.plotly_chart(fig_gantt, use_container_width=True)

        latest_night = nights[0]
        stage_mins = df_nights[df_nights['Night'] == latest_night].groupby('Stage')['Minutes'].sum().to_dict()
        def _fmt_m(m):
            return f"{int(m//60)}h {int(m%60)}m" if m >= 60 else f"{int(m)}m"
        st.caption(
            f"Insight ({latest_night.strftime('%b %d')}): "
            f"Deep {_fmt_m(stage_mins.get('Deep', 0))} • "
            f"Light {_fmt_m(stage_mins.get('Light', 0))} • "
            f"REM {_fmt_m(stage_mins.get('REM', 0))} • "
            f"Awake {_fmt_m(stage_mins.get('Awake', 0))}."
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
         tot_km = activ_recent['Distance (km)'].sum()
         tot_hrs = activ_recent['Duration (min)'].sum() / 60.0
         top_type = activ_recent['ShortType'].mode().iloc[0] if not activ_recent.empty else "Activity"
         st.caption(f"Insight: {len(activ_recent)} recent sessions totaling {tot_km:.1f} km and {tot_hrs:.1f} hrs (most frequent: {top_type}).")

with p2: # Daily Steps Trend
    df_steps_30 = df_daily.tail(30)
    fig_tr = px.bar(df_steps_30, x='Date', y='Steps')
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
    if not df_steps_30.empty:
        days_10k = int((df_steps_30['Steps'] >= 10000).sum())
        st.caption(f"Insight: 30-day avg {df_steps_30['Steps'].mean():,.0f} steps/day; {days_10k}/{len(df_steps_30)} days reached 10k+.")

# --- Row 5: Long-Term Stats (1-Year Window) ---
st.markdown("### ⚖️ Long Term Stats (1-Year Trend)")
one_year_cutoff = df_daily['Date'].max() - pd.Timedelta(days=365) if not df_daily.empty else pd.Timestamp.now()
df_1y = df_daily[df_daily['Date'] >= one_year_cutoff].copy()
l1, l2 = st.columns(2, gap="large")

with l1:
    if 'VO2Max' in df_1y.columns:
        df_vo2 = df_1y.copy()
        df_vo2['VO2Max'] = df_vo2['VO2Max'].where(df_vo2['VO2Max'] > 0)
        fig_vo2 = px.line(df_vo2, x='Date', y='VO2Max', markers=True)
        fig_vo2.update_traces(
            connectgaps=False,
            line_color="#775DD0", marker=dict(size=6, color="#775DD0", line=dict(width=2, color="#0b0c0e")),
            hovertemplate="Date: %{x}<br>VO2 Max: %{y:.1f}<extra></extra>"
        )
        fig_vo2.update_layout(
            title=dict(text="VO2 Max Trend (1Y)", font=dict(size=18, color="#e0e0e0")),
            template="plotly_dark", height=320,
            yaxis=dict(title="VO2 Max", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            xaxis=dict(title=""),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=50, l=10, r=10, b=10)
        )
        st.plotly_chart(fig_vo2, use_container_width=True)
        valid_vo2 = df_vo2['VO2Max'].dropna()
        if len(valid_vo2) >= 2:
            delta_v = valid_vo2.iloc[-1] - valid_vo2.iloc[0]
            st.caption(f"Insight: Latest VO2 Max is {valid_vo2.iloc[-1]:.1f} ({delta_v:+.1f} across {len(valid_vo2)} recorded days).")
        elif len(valid_vo2) == 1:
            st.caption(f"Insight: Latest recorded VO2 Max is {valid_vo2.iloc[-1]:.1f} (1 recorded day so far).")
        else:
            st.caption("Insight: No non-zero VO2 Max readings recorded in the last year yet.")

with l2:
    if 'HRV_ms' in df_1y.columns:
        df_hrv = df_1y.copy()
        df_hrv['HRV_ms'] = df_hrv['HRV_ms'].where(df_hrv['HRV_ms'] > 0)
        fig_hrv = px.line(df_hrv, x='Date', y='HRV_ms', markers=True)
        fig_hrv.update_traces(
            connectgaps=False,
            line_color="#008FFB", marker=dict(size=6, color="#008FFB", line=dict(width=2, color="#0b0c0e")),
            hovertemplate="Date: %{x}<br>HRV: %{y:.0f} ms<extra></extra>"
        )
        fig_hrv.update_layout(
            title=dict(text="HRV Status (1Y, ms)", font=dict(size=18, color="#e0e0e0")),
            template="plotly_dark", height=320,
            yaxis=dict(title="Average HRV (ms)", showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            xaxis=dict(title=""),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=50, l=10, r=10, b=10)
        )
        st.plotly_chart(fig_hrv, use_container_width=True)
        valid_hrv = df_hrv['HRV_ms'].dropna()
        if not valid_hrv.empty:
            avg_7d = valid_hrv.tail(7).mean()
            avg_1y = valid_hrv.mean()
            diff_hrv = avg_7d - avg_1y
            hrv_signal = "above baseline (well recovered)" if diff_hrv >= 2 else ("below baseline (elevated fatigue)" if diff_hrv <= -2 else "in line with baseline")
            st.caption(f"Insight: 7-day avg HRV is {avg_7d:.0f} ms vs {avg_1y:.0f} ms 1Y avg — {hrv_signal}.")
        else:
            st.caption("Insight: No non-zero HRV readings recorded in the last year.")
