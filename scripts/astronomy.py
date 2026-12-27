"""
Astronomical calculations used by the observatory scene (standard library only).

Everything here is computed, not drawn by hand:
  * Moon phase (illuminated fraction, age, waxing/waning) - Meeus, low-precision series
  * Heliocentric positions of the eight planets - Standish/JPL Keplerian elements (1800-2050)
  * Solar altitude, sunrise and sunset for an optional observer location - NOAA solar equations
  * Day phase (morning / afternoon / evening / night) and season

Accuracy is far better than the illustration needs (Moon ~0.3 deg, planets < 1 deg of
heliocentric longitude for the covered period).
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

DEG = math.pi / 180.0


# --------------------------------------------------------------------------- #
# Time
# --------------------------------------------------------------------------- #

def julian_day(dt: datetime) -> float:
    """Julian Day for a timezone-aware datetime (converted to UTC)."""
    dt = dt.astimezone(timezone.utc)
    year, month = dt.year, dt.month
    day = dt.day + (dt.hour + dt.minute / 60 + dt.second / 3600) / 24
    if month <= 2:
        year -= 1
        month += 12
    a = year // 100
    b = 2 - a + a // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5


def centuries_since_j2000(dt: datetime) -> float:
    return (julian_day(dt) - 2451545.0) / 36525.0


def wrap360(angle: float) -> float:
    return angle % 360.0


# --------------------------------------------------------------------------- #
# Sun (geocentric ecliptic longitude) - Meeus ch. 25, low accuracy
# --------------------------------------------------------------------------- #

def sun_longitude(T: float) -> float:
    L0 = wrap360(280.46646 + 36000.76983 * T + 0.0003032 * T * T)
    M = wrap360(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    Mr = M * DEG
    C = ((1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(Mr)
         + (0.019993 - 0.000101 * T) * math.sin(2 * Mr)
         + 0.000289 * math.sin(3 * Mr))
    return wrap360(L0 + C)


# --------------------------------------------------------------------------- #
# Moon - Meeus ch. 47 truncated (largest terms only)
# --------------------------------------------------------------------------- #

def moon_longitude(T: float) -> float:
    Lp = wrap360(218.3164477 + 481267.88123421 * T - 0.0015786 * T * T)
    D = wrap360(297.8501921 + 445267.1114034 * T - 0.0018819 * T * T)
    M = wrap360(357.5291092 + 35999.0502909 * T - 0.0001536 * T * T)
    Mp = wrap360(134.9633964 + 477198.8675055 * T + 0.0087414 * T * T)
    F = wrap360(93.2720950 + 483202.0175233 * T - 0.0036539 * T * T)
    d, m, mp, f = D * DEG, M * DEG, Mp * DEG, F * DEG
    E = 1 - 0.002516 * T - 0.0000074 * T * T
    sum_l = (6288774 * math.sin(mp)
             + 1274027 * math.sin(2 * d - mp)
             + 658314 * math.sin(2 * d)
             + 213618 * math.sin(2 * mp)
             - 185116 * E * math.sin(m)
             - 114332 * math.sin(2 * f)
             + 58793 * math.sin(2 * d - 2 * mp)
             + 57066 * E * math.sin(2 * d - m - mp)
             + 53322 * math.sin(2 * d + mp)
             + 45758 * E * math.sin(2 * d - m)
             - 40923 * E * math.sin(m - mp)
             - 34720 * math.sin(d)
             - 30383 * E * math.sin(m + mp)
             + 15327 * math.sin(2 * d - 2 * f)
             - 12528 * math.sin(mp + 2 * f)
             + 10980 * math.sin(mp - 2 * f))
    return wrap360(Lp + sum_l / 1_000_000)


def moon_phase(dt: datetime) -> dict:
    """
    Illuminated fraction and age of the Moon.

    The phase angle is approximated by the geocentric elongation in longitude
    (ignoring the Moon's small ecliptic latitude), which is accurate to a few
    tenths of a degree - more than enough to draw the terminator correctly.
    """
    T = centuries_since_j2000(dt)
    elongation = wrap360(moon_longitude(T) - sun_longitude(T))      # 0 = new, 180 = full
    illuminated = (1 - math.cos(elongation * DEG)) / 2
    synodic = 29.530588853
    age_days = elongation / 360.0 * synodic
    waxing = elongation < 180.0
    if elongation < 22.5 or elongation >= 337.5:
        name = "New Moon"
    elif elongation < 67.5:
        name = "Waxing Crescent"
    elif elongation < 112.5:
        name = "First Quarter"
    elif elongation < 157.5:
        name = "Waxing Gibbous"
    elif elongation < 202.5:
        name = "Full Moon"
    elif elongation < 247.5:
        name = "Waning Gibbous"
    elif elongation < 292.5:
        name = "Last Quarter"
    else:
        name = "Waning Crescent"
    return {
        "elongation_deg": round(elongation, 2),
        "illuminated_fraction": round(illuminated, 4),
        "age_days": round(age_days, 2),
        "waxing": waxing,
        "name": name,
    }


# --------------------------------------------------------------------------- #
# Planets - Standish, "Keplerian Elements for Approximate Positions of the
# Major Planets" (JPL), table valid 1800 AD - 2050 AD.  Columns:
# a [au], e, I [deg], L [deg], long.peri [deg], long.node [deg]; rates per century.
# --------------------------------------------------------------------------- #

PLANET_ELEMENTS = {
    "Mercury": ((0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593),
                (0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081)),
    "Venus": ((0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255),
              (0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418)),
    "Earth": ((1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0),
              (0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0)),
    "Mars": ((1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891),
             (0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343)),
    "Jupiter": ((5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909),
                (-0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106)),
    "Saturn": ((9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448),
               (-0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794)),
    "Uranus": ((19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503),
               (-0.00196176, -0.00004397, -0.00242939, 428.48202785, 0.40805281, 0.04240589)),
    "Neptune": ((30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574),
                (0.00026291, 0.00005105, 0.00035372, 218.45945325, -0.32241464, -0.00508664)),
}


def _kepler(M_deg: float, e: float) -> float:
    """Solve Kepler's equation E - e sin E = M (degrees in, degrees out)."""
    e_star = e / DEG
    E = M_deg + e_star * math.sin(M_deg * DEG)
    for _ in range(12):
        dM = M_deg - (E - e_star * math.sin(E * DEG))
        dE = dM / (1 - e * math.cos(E * DEG))
        E += dE
        if abs(dE) < 1e-7:
            break
    return E


def planet_positions(dt: datetime) -> list[dict]:
    """Heliocentric ecliptic positions (x, y in au, longitude in deg) of the eight planets."""
    T = centuries_since_j2000(dt)
    out = []
    for name, (base, rate) in PLANET_ELEMENTS.items():
        a, e, I, L, peri, node = (b + r * T for b, r in zip(base, rate))
        omega = peri - node
        M = L - peri
        M = (M + 180) % 360 - 180
        E = _kepler(M, e)
        xp = a * (math.cos(E * DEG) - e)
        yp = a * math.sqrt(1 - e * e) * math.sin(E * DEG)
        co, so = math.cos(omega * DEG), math.sin(omega * DEG)
        cn, sn = math.cos(node * DEG), math.sin(node * DEG)
        ci = math.cos(I * DEG)
        x = (co * cn - so * sn * ci) * xp + (-so * cn - co * sn * ci) * yp
        y = (co * sn + so * cn * ci) * xp + (-so * sn + co * cn * ci) * yp
        out.append({
            "name": name,
            "a_au": round(a, 4),
            "x_au": round(x, 5),
            "y_au": round(y, 5),
            "r_au": round(math.hypot(x, y), 4),
            "longitude_deg": round(wrap360(math.degrees(math.atan2(y, x))), 2),
        })
    return out


# --------------------------------------------------------------------------- #
# Sun altitude / sunrise / sunset (NOAA) for an optional observer
# --------------------------------------------------------------------------- #

def solar_position(dt: datetime, latitude: float, longitude: float) -> dict:
    """Solar altitude and azimuth (deg) for a timezone-aware datetime and site."""
    T = centuries_since_j2000(dt)
    L0 = wrap360(280.46646 + 36000.76983 * T + 0.0003032 * T * T)
    M = wrap360(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    e = 0.016708634 - 0.000042037 * T - 0.0000001267 * T * T
    Mr = M * DEG
    C = ((1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(Mr)
         + (0.019993 - 0.000101 * T) * math.sin(2 * Mr) + 0.000289 * math.sin(3 * Mr))
    true_long = L0 + C
    omega = 125.04 - 1934.136 * T
    app_long = true_long - 0.00569 - 0.00478 * math.sin(omega * DEG)
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(omega * DEG)
    decl = math.degrees(math.asin(math.sin(eps * DEG) * math.sin(app_long * DEG)))
    y = math.tan(eps / 2 * DEG) ** 2
    eq_time = 4 * math.degrees(
        y * math.sin(2 * L0 * DEG) - 2 * e * math.sin(Mr) + 4 * e * y * math.sin(Mr) * math.cos(2 * L0 * DEG)
        - 0.5 * y * y * math.sin(4 * L0 * DEG) - 1.25 * e * e * math.sin(2 * Mr))
    utc = dt.astimezone(timezone.utc)
    minutes = utc.hour * 60 + utc.minute + utc.second / 60
    true_solar_time = (minutes + eq_time + 4 * longitude) % 1440
    hour_angle = true_solar_time / 4 - 180
    lat_r, dec_r, ha_r = latitude * DEG, decl * DEG, hour_angle * DEG
    cos_zenith = math.sin(lat_r) * math.sin(dec_r) + math.cos(lat_r) * math.cos(dec_r) * math.cos(ha_r)
    zenith = math.degrees(math.acos(max(-1.0, min(1.0, cos_zenith))))
    altitude = 90 - zenith
    return {"altitude_deg": altitude, "declination_deg": decl, "equation_of_time_min": eq_time}


def sunrise_sunset(date_local: datetime, latitude: float, longitude: float) -> tuple[datetime | None, datetime | None]:
    """Sunrise and sunset (local, same tzinfo as date_local) for the civil date; None in polar day/night."""
    noon = date_local.replace(hour=12, minute=0, second=0, microsecond=0)
    sp = solar_position(noon, latitude, longitude)
    decl, eq_time = sp["declination_deg"], sp["equation_of_time_min"]
    lat_r, dec_r = latitude * DEG, decl * DEG
    cos_ha = (math.cos(90.833 * DEG) / (math.cos(lat_r) * math.cos(dec_r))) - math.tan(lat_r) * math.tan(dec_r)
    if cos_ha < -1 or cos_ha > 1:
        return None, None
    ha = math.degrees(math.acos(cos_ha))
    sunrise_utc_min = 720 - 4 * (longitude + ha) - eq_time
    sunset_utc_min = 720 - 4 * (longitude - ha) - eq_time
    midnight_utc = datetime(date_local.year, date_local.month, date_local.day, tzinfo=timezone.utc)
    rise = (midnight_utc + timedelta(minutes=sunrise_utc_min)).astimezone(date_local.tzinfo)
    sett = (midnight_utc + timedelta(minutes=sunset_utc_min)).astimezone(date_local.tzinfo)
    return rise, sett


# --------------------------------------------------------------------------- #
# Day phase and season
# --------------------------------------------------------------------------- #

def day_phase(local_dt: datetime, latitude: float | None = None, longitude: float | None = None) -> dict:
    """
    One of morning / afternoon / evening / night.

    With a site, the phase follows the real solar altitude (night below -12 deg,
    morning while the Sun is rising and below 20 deg, evening while setting and
    below 20 deg, afternoon otherwise).  Without a site, wall-clock hours are used.
    """
    if latitude is not None and longitude is not None:
        alt_now = solar_position(local_dt, latitude, longitude)["altitude_deg"]
        alt_later = solar_position(local_dt + timedelta(minutes=10), latitude, longitude)["altitude_deg"]
        rising = alt_later > alt_now
        if alt_now < -12:
            phase = "night"
        elif alt_now < 20:
            phase = "morning" if rising else "evening"
        else:
            phase = "afternoon"
        return {"phase": phase, "sun_altitude_deg": round(alt_now, 2), "method": "solar altitude"}
    hour = local_dt.hour + local_dt.minute / 60
    if 5 <= hour < 10:
        phase = "morning"
    elif 10 <= hour < 17:
        phase = "afternoon"
    elif 17 <= hour < 20:
        phase = "evening"
    else:
        phase = "night"
    return {"phase": phase, "sun_altitude_deg": None, "method": "wall clock"}


def season(local_dt: datetime, latitude: float | None) -> str:
    month = local_dt.month
    northern = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
                6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"}[month]
    if latitude is not None and latitude < 0:
        return {"winter": "summer", "summer": "winter", "spring": "autumn", "autumn": "spring"}[northern]
    return northern


if __name__ == "__main__":
    # Self-check against published events (times UTC):
    #   2024-01-11 11:57 new moon, 2024-01-25 17:54 full moon, 2000-01-06 18:14 new moon
    for stamp in ("2024-01-11T11:57", "2024-01-25T17:54", "2000-01-06T18:14"):
        when = datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc)
        print(stamp, moon_phase(when))
    now = datetime.now(timezone.utc)
    print("Moon now:", moon_phase(now))
    for p in planet_positions(now):
        print(f"  {p['name']:8s} lon={p['longitude_deg']:7.2f} deg  r={p['r_au']:.3f} au")
