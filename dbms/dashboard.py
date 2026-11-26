
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import datetime, timezone

from app import DEVICE_IDS, get_sensor_data


# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Real-Time IoT Monitoring",
    page_icon="📡",
    layout="wide"
)


# -----------------------------------
# CUSTOM DESIGN
# -----------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1220;
    color: #f1f5f9;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
}

[data-testid="stMetric"] {
    background: #17263b;
    border: 1px solid #29415e;
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stMetricLabel"] {
    color: #a9bdd3 !important;
}

[data-testid="stMetricValue"] {
    color: #38bdf8 !important;
}

[data-testid="stSidebar"] {
    background-color: #142136;
}

h1, h2, h3 {
    color: #f8fafc !important;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------------
# HEADER
# -----------------------------------

st.title("📡 Industrial IoT Monitoring System")

st.caption(
    "REAL-TIME SENSOR ANALYTICS | APACHE CASSANDRA"
)

st.divider()


# -----------------------------------
# SIDEBAR
# -----------------------------------

st.sidebar.title("Monitoring Controls")

device_id = st.sidebar.selectbox(
    "Select Device",
    DEVICE_IDS
)

reading_date = st.sidebar.date_input(
    "Monitoring Date",
    value=datetime.now(timezone.utc).date()
)

st.sidebar.info("Automatic refresh: 2 seconds")


# -----------------------------------
# LIVE DASHBOARD
# -----------------------------------

@st.fragment(run_every="2s")
def show_dashboard():

    try:

        # IMPORTANT: Fetch fresh data every refresh
        df = get_sensor_data(
            device_id,
            reading_date,
            limit=200
        )

        if df.empty:

            st.warning(
                "No data found for this device and date. "
                "Check sensor_generator.py."
            )
            return

        # Get newest record using timestamp
        latest = df.loc[
            df["reading_time"].idxmax()
        ]

        # -----------------------------------
        # DEVICE STATUS
        # -----------------------------------

        # -----------------------------------
# DEVICE STATUS
# -----------------------------------

        st.subheader(f"📊 Device Overview - {device_id}")

        last_update = latest["reading_time"]

        st.write(
        f"Last sensor update: "
        f"{last_update.strftime('%Y-%m-%d %H:%M:%S UTC')}"
)
        # -----------------------------------
        # SENSOR METRICS
        # -----------------------------------

        st.subheader("Live Sensor Measurements")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "🌡️ Temperature",
            f"{latest['temperature']:.2f} °C"
        )

        c2.metric(
            "💧 Humidity",
            f"{latest['humidity']:.2f} %"
        )

        c3.metric(
            "🌬️ Pressure",
            f"{latest['pressure']:.2f} hPa"
        )

        c4.metric(
            "📳 Vibration",
            f"{latest['vibration']:.2f}"
        )

        st.divider()

        # -----------------------------------
        # STATISTICS
        # -----------------------------------

        st.subheader("📈 Sensor Data Statistics")

        a, b, c = st.columns(3)

        a.metric(
            "Records Loaded",
            len(df)
        )

        b.metric(
            "Selected Device",
            device_id
        )

        c.metric(
            "Monitoring Date",
            str(reading_date)
        )

        # -----------------------------------
        # CHART SETTINGS
        # -----------------------------------

        chart_style = {
            "template": "plotly_dark",
            "paper_bgcolor": "#17263b",
            "plot_bgcolor": "#17263b",
            "font": {
                "color": "#e2e8f0"
            },
            "margin": {
                "l": 30,
                "r": 25,
                "t": 60,
                "b": 40
            }
        }

        # -----------------------------------
        # TEMPERATURE LINE CHART
        # -----------------------------------

        st.subheader("🌡️ Temperature Monitoring")

        fig1 = px.line(
            df,
            x="reading_time",
            y="temperature",
            markers=True,
            title="Temperature Trend",
            labels={
                "reading_time": "Time",
                "temperature": "Temperature (°C)"
            }
        )

        fig1.update_traces(
            line=dict(color="#38bdf8", width=3),
            marker=dict(size=5)
        )

        fig1.update_layout(**chart_style)

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

        # -----------------------------------
        # HUMIDITY AREA CHART
        # -----------------------------------

        st.subheader("💧 Humidity Monitoring")

        fig2 = px.area(
            df,
            x="reading_time",
            y="humidity",
            title="Humidity Trend",
            labels={
                "reading_time": "Time",
                "humidity": "Humidity (%)"
            }
        )

        fig2.update_traces(
            line_color="#34d399",
            fillcolor="rgba(52,211,153,0.20)"
        )

        fig2.update_layout(**chart_style)

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        # -----------------------------------
        # PRESSURE AND VIBRATION
        # -----------------------------------

        left, right = st.columns(2)

        with left:

            st.subheader("🌬️ Pressure")

            fig3 = px.bar(
                df.tail(30),
                x="reading_time",
                y="pressure",
                title="Recent Pressure Readings"
            )

            fig3.update_traces(
                marker_color="#a78bfa"
            )

            fig3.update_layout(**chart_style)

            st.plotly_chart(
                fig3,
                use_container_width=True
            )

        with right:

            st.subheader("📳 Vibration")

            fig4 = px.scatter(
                df,
                x="reading_time",
                y="vibration",
                title="Vibration Distribution"
            )

            fig4.update_traces(
                marker=dict(
                    color="#fb923c",
                    size=9
                )
            )

            fig4.update_layout(**chart_style)

            st.plotly_chart(
                fig4,
                use_container_width=True
            )

        # -----------------------------------
        # SENSOR TABLE
        # -----------------------------------

        st.divider()

        st.subheader("📋 Latest Sensor Records")

        display_df = df.sort_values(
            "reading_time",
            ascending=False
        ).head(50).copy()

        display_df["reading_time"] = (
            display_df["reading_time"].dt.strftime(
                "%Y-%m-%d %H:%M:%S UTC"
            )
        )

        display_df = display_df.rename(
            columns={
                "device_id": "Device ID",
                "reading_date": "Date",
                "reading_time": "Timestamp",
                "temperature": "Temperature (°C)",
                "humidity": "Humidity (%)",
                "pressure": "Pressure (hPa)",
                "vibration": "Vibration"
            }
        )

        st.dataframe(
            display_df.style.format({
                "Temperature (°C)": "{:.2f}",
                "Humidity (%)": "{:.2f}",
                "Pressure (hPa)": "{:.2f}",
                "Vibration": "{:.2f}"
            }).background_gradient(
                subset=[
                    "Temperature (°C)",
                    "Humidity (%)",
                    "Pressure (hPa)",
                    "Vibration"
                ],
                cmap="YlGnBu"
            ),
            use_container_width=True,
            hide_index=True,
            height=400
        )

        # -----------------------------------
        # CSV DOWNLOAD
        # -----------------------------------

        st.download_button(
            "⬇️ Download Sensor Data",
            data=df.to_csv(index=False),
            file_name=f"{device_id}_sensor_data.csv",
            mime="text/csv"
        )

    except Exception as e:

        st.error(f"Dashboard error: {e}")


show_dashboard()
