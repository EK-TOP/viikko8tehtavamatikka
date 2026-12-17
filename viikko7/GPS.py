from math import asin, cos, radians, sin, sqrt

import folium
import matplotlib.mlab as mlab
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium


DATA_URL = "https://github.com/EK-TOP/viikko8tehtavamatikka/blob/main/viikko7/location/Location.csv"
TIME = "Time (s)"
ACCURACY = "Horizontal Accuracy (m)"
LATITUDE = "Latitude (°)"
LONGITUDE = "Longitude (°)"
VELOCITY = "Velocity (m/s)"
ACCELERATION = "Linear Acceleration z (m/s^2)"


def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(min(1.0, a)))
    return c * 6371


def power_spectrum(values, rate):
    segment_length = min(len(values), int(rate * 10))
    segment_length -= segment_length % 2
    power, frequencies = mlab.psd(
        values, NFFT=segment_length, Fs=rate,
        detrend=mlab.detrend_mean, noverlap=segment_length // 2,
    )
    return frequencies, power


st.set_page_config(page_title="GPS-mittauksen analyysi", layout="wide")
st.title("GPS-mittauksen analyysi")

try:
    df = pd.read_csv(f"{DATA_URL}/location/Location.csv")
    acc = pd.read_csv(f"{DATA_URL}/linearacceleration/Linear%20Acceleration.csv")
except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
    st.error(f"Mittausaineiston lukeminen epäonnistui: {error}")
    st.stop()

for data, required in (
    (df, [TIME, ACCURACY, LATITUDE, LONGITUDE, VELOCITY]),
    (acc, [TIME, ACCELERATION]),
):
    missing = [column for column in required if column not in data.columns]
    if missing:
        st.error(f"Mittausaineistosta puuttuu sarakkeita: {', '.join(missing)}")
        st.stop()

acc_times = acc[TIME].to_numpy(dtype=float)
if len(acc_times) < 2 or not np.all(np.diff(acc_times) > 0):
    st.error("Kiihtyvyysaineistossa on oltava vähintään kaksi kasvavassa järjestyksessä olevaa aikaleimaa.")
    st.stop()

df = df[
    df[ACCURACY].between(0, 5)
    & df[TIME].between(acc_times[0], acc_times[-1])
].reset_index(drop=True)
if len(df) < 2:
    st.error("Yhteisellä aikavälillä tarvitaan vähintään kaksi riittävän tarkkaa GPS-pistettä.")
    st.stop()

start, end = df[TIME].iloc[[0, -1]]
duration = end - start
if duration <= 0:
    st.error("Viimeisen GPS-mittausajan on oltava ensimmäistä myöhempi.")
    st.stop()
sample_rate = 1 / np.median(np.diff(acc_times))
sample_count = round(duration * sample_rate) + 1
times = np.linspace(start, end, sample_count)
sample_rate = (sample_count - 1) / duration
signal = np.interp(times, acc_times, acc[ACCELERATION])

route = df.reset_index(drop=True).copy()
route["Etäisyys (m)"] = np.zeros(len(route))
for i in range(len(route) - 1):
    lon_1 = route.loc[i, LONGITUDE]
    lon_2 = route.loc[i + 1, LONGITUDE]
    lat_1 = route.loc[i, LATITUDE]
    lat_2 = route.loc[i + 1, LATITUDE]
    route.loc[i + 1, "Etäisyys (m)"] = haversine(lon_1, lat_1, lon_2, lat_2) * 1000

route["Matka (m)"] = route["Etäisyys (m)"].cumsum()
route["Kulunut aika (s)"] = route[TIME] - route[TIME].iloc[0]
elapsed = route["Kulunut aika (s)"].iloc[-1]
distance = route["Matka (m)"].iloc[-1]
average_speed = distance / elapsed

padding = int(5 * sample_rate)
padded = np.pad(signal, (padding, padding), mode="reflect")
filter_frequencies = np.fft.rfftfreq(len(padded), d=1 / sample_rate)
gain = (filter_frequencies >= 0.7) & (filter_frequencies <= 3.0)
filtered = np.fft.irfft(np.fft.rfft(padded) * gain, n=len(padded))[padding:-padding]

threshold = 0.3 * filtered.std()
minimum_spacing = int(0.3 * sample_rate)
candidates = np.flatnonzero(
    (filtered[1:-1] > filtered[:-2])
    & (filtered[1:-1] >= filtered[2:])
    & (filtered[1:-1] > threshold)
) + 1
peaks = []
for index in candidates:
    if not peaks or index - peaks[-1] >= minimum_spacing:
        peaks.append(index)
    elif filtered[index] > filtered[peaks[-1]]:
        peaks[-1] = index
peaks = np.array(peaks, dtype=int)
if len(peaks) == 0:
    st.error("Suodatetusta kiihtyvyysdatasta ei löytynyt askelhuippuja.")
    st.stop()

boundaries = np.linspace(0, len(times) - 1, int(np.ceil(duration / 20)) + 1, dtype=int)
fourier_steps = 0.0
for first, last in zip(boundaries[:-1], boundaries[1:]):
    frequencies, power = power_spectrum(filtered[first:last], sample_rate)
    band = (frequencies >= 0.7) & (frequencies <= 3.0)
    step_frequency = frequencies[band][np.argmax(power[band])]
    fourier_steps += step_frequency * (times[last] - times[first])

step_length = float(distance) / len(peaks)
st.write(f"Askelmäärä suodatetuista huipuista: {len(peaks)}")
st.write(f"Askelmäärä Fourier-analyysillä: {round(fourier_steps)}")
st.write(f"Keskinopeus: {average_speed:.2f} m/s ({average_speed * 3.6:.2f} km/h)")
st.write(f"Kokonaismatka: {distance:.1f} m")
st.write(f"Aika ensimmäisestä viimeiseen pisteeseen: {elapsed:.1f} s")
st.write(f"Askelpituus: {step_length:.2f} m")
st.caption("Askelmäärät ovat arvioita. Mukana ovat GPS-pisteet, joiden tarkkuusarvio on enintään 5 m.")

st.header("Suodatettu Z-kiihtyvyys")
fig, ax = plt.subplots(figsize=(12, 4))
ax.plot(times - start, filtered)
ax.plot(times[peaks] - start, filtered[peaks], "r.", markersize=2)
ax.set_xlabel("Aika (s)")
ax.set_ylabel("Kiihtyvyys (m/s²)")
ax.set_title("Suodatettu Z-kiihtyvyys")
st.pyplot(fig)
plt.close(fig)

st.header("Z-kiihtyvyyden tehospektritiheys")
frequencies, power = power_spectrum(filtered, sample_rate)
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(frequencies, power)
ax.set_xlim(0, 5)
ax.set_xlabel("Taajuus (Hz)")
ax.set_ylabel("Tehospektritiheys (m/s²)²/Hz")
ax.set_title("Z-kiihtyvyyden tehospektritiheys")
st.pyplot(fig)
plt.close(fig)

st.header("Kuljettu matka")
st.line_chart(route, x=TIME, y="Matka (m)", x_label="Aika (s)", y_label="Etäisyys (m)")

st.header("Mitattu nopeus")
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(route[TIME], route[VELOCITY])
ax.set_xlabel("Aika (s)")
ax.set_ylabel("Mitattu nopeus (m/s)")
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

st.header("Reitti")
coordinates = list(zip(route[LATITUDE], route[LONGITUDE]))
my_map = folium.Map(
    location=[route[LATITUDE].mean(), route[LONGITUDE].mean()],
    zoom_start=15,
    tiles="OpenStreetMap",
)
folium.PolyLine(coordinates, color="blue", weight=3.5, opacity=1).add_to(my_map)
folium.Marker(coordinates[0], tooltip="Alku").add_to(my_map)
folium.Marker(coordinates[-1], tooltip="Loppu").add_to(my_map)
my_map.fit_bounds(coordinates)
st_folium(my_map, height=450, use_container_width=True, returned_objects=[])
