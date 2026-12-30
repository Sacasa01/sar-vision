"""Unit tests for DJI SRT parsing, pinhole WGS84 projection, and GPX/GeoJSON export (T-UNI-08..09)."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from sar_vision.common.schemas import DetectionCandidate, GeoPoint
from sar_vision.telemetry.projector import (
    FrameTelemetry,
    exportConfirmedGeoJson,
    exportConfirmedGpx,
    parseDjiSrtBlock,
    projectPixelToWgs84,
)


@pytest.mark.unit
def test_dji_srt_parsing_and_pinhole_projection_signs() -> None:
    """T-UNI-08: Optical nadir centre matches drone GPS and West longitudes remain negative."""
    srtBlock = """
    12
    00:00:04,000 --> 00:00:04,040
    2027-03-20 10:15:30,000
    [iso : 100] [latitude: 40.781234] [longitude: -3.984567] [rel_alt: 60.000 abs_alt: 1320.000] [gb_yaw: 0.0 gb_pitch: -90.0]
    """
    telem = parseDjiSrtBlock(srtBlock)
    assert telem is not None
    assert telem.latitude == pytest.approx(40.781234)
    assert telem.longitude == pytest.approx(-3.984567)
    assert telem.relativeAltitudeMeters == pytest.approx(60.0)

    # Centro óptico en nadir cae exactamente en el GPS del dron
    centerGeo = projectPixelToWgs84(2000.0, 1500.0, 4000, 3000, telem)
    assert centerGeo.latitude == pytest.approx(telem.latitude, abs=1e-7)
    assert centerGeo.longitude == pytest.approx(telem.longitude, abs=1e-7)

    # Con yaw=0° (Norte), moverse a la derecha aumenta longitud Este (se acerca a 0 desde -3.98)
    rightNorth = projectPixelToWgs84(2400.0, 1500.0, 4000, 3000, telem)
    assert rightNorth.longitude > telem.longitude
    assert rightNorth.longitude < 0.0
    assert rightNorth.latitude == pytest.approx(telem.latitude, abs=1e-7)

    # Con yaw=90° (Este), derecha del dron apunta al Sur -> latitud disminuye
    eastPose = FrameTelemetry(
        latitude=40.781234,
        longitude=-3.984567,
        relativeAltitudeMeters=60.0,
        gimbalYawDeg=90.0,
        gimbalPitchDeg=-90.0,
    )
    rightEast = projectPixelToWgs84(2400.0, 1500.0, 4000, 3000, eastPose)
    assert rightEast.latitude < eastPose.latitude


@pytest.mark.unit
def test_gpx_and_geojson_standards_compliance(tmp_path: Path) -> None:
    """T-UNI-09: Only CONFIRMED targets export; GeoJSON uses [lon, lat], GPX uses (lat, lon)."""
    cConfirmed = DetectionCandidate(
        candidateId="det-0001",
        bboxXyxy=(100, 100, 126, 134),
        rawConfidence=0.62,
        adjustedConfidence=0.74,
        chromaticScore=0.80,
        estimatedGps=GeoPoint(latitude=40.7815, longitude=-3.9842, uncertaintyRadiusMeters=3.4),
        operatorStatus="CONFIRMED",
    )
    cRejected = DetectionCandidate(
        candidateId="det-0002",
        bboxXyxy=(500, 500, 520, 525),
        rawConfidence=0.31,
        adjustedConfidence=0.31,
        estimatedGps=GeoPoint(latitude=40.7801, longitude=-3.9899, uncertaintyRadiusMeters=4.1),
        operatorStatus="REJECTED",
    )

    geoPath = exportConfirmedGeoJson([cConfirmed, cRejected], tmp_path / "out.geojson")
    payload = json.loads(geoPath.read_text(encoding="utf-8"))
    assert payload["type"] == "FeatureCollection"
    assert len(payload["features"]) == 1
    coords = payload["features"][0]["geometry"]["coordinates"]
    assert coords == [-3.9842, 40.7815]

    gpxPath = exportConfirmedGpx([cConfirmed, cRejected], tmp_path / "out.gpx")
    root = ET.parse(gpxPath).getroot()
    ns = {"gpx": "http://www.topografix.com/GPX/1/1"}
    wpts = root.findall("gpx:wpt", ns)
    assert len(wpts) == 1
    assert float(wpts[0].attrib["lat"]) == pytest.approx(40.7815)
    assert float(wpts[0].attrib["lon"]) == pytest.approx(-3.9842)
