"""Pure-Python DJI SRT parsing, pinhole ground projection to WGS84, and GPX/GeoJSON export."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

from sar_vision.common.schemas import DetectionCandidate, GeoPoint

EARTH_RADIUS_METERS = 6_378_137.0


@dataclass(frozen=True)
class FrameTelemetry:
    """Drone pose and camera intrinsics for a single frame."""

    latitude: float
    longitude: float
    relativeAltitudeMeters: float
    gimbalYawDeg: float = 0.0
    gimbalPitchDeg: float = -90.0
    horizontalFovDeg: float = 69.0
    timestamp: str | None = None


def parseDjiSrtBlock(blockText: str) -> FrameTelemetry | None:
    """Extract GPS, relative altitude, and optional yaw/pitch from a DJI SRT subtitle block."""
    latMatch = re.search(r"latitude\s*:\s*([+-]?\d+(?:\.\d+)?)", blockText, flags=re.IGNORECASE)
    lonMatch = re.search(r"longitude\s*:\s*([+-]?\d+(?:\.\d+)?)", blockText, flags=re.IGNORECASE)
    if not latMatch or not lonMatch:
        return None

    altMatch = re.search(r"rel_alt\s*:\s*([+-]?\d+(?:\.\d+)?)", blockText, flags=re.IGNORECASE)
    alt = float(altMatch.group(1)) if altMatch else 50.0

    yawMatch = re.search(r"gb_yaw\s*:\s*([+-]?\d+(?:\.\d+)?)", blockText, flags=re.IGNORECASE)
    pitchMatch = re.search(r"gb_pitch\s*:\s*([+-]?\d+(?:\.\d+)?)", blockText, flags=re.IGNORECASE)
    tsMatch = re.search(r"(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})", blockText)

    return FrameTelemetry(
        latitude=float(latMatch.group(1)),
        longitude=float(lonMatch.group(1)),
        relativeAltitudeMeters=max(1.0, alt),
        gimbalYawDeg=float(yawMatch.group(1)) if yawMatch else 0.0,
        gimbalPitchDeg=float(pitchMatch.group(1)) if pitchMatch else -90.0,
        timestamp=tsMatch.group(1) if tsMatch else None,
    )


def projectPixelToWgs84(
    pixelX: float,
    pixelY: float,
    imgWidth: int,
    imgHeight: int,
    telemetry: FrameTelemetry,
) -> GeoPoint:
    """Project an image pixel to approximate ground WGS84 coordinates (flat-earth nadir/oblique)."""
    fovRad = math.radians(telemetry.horizontalFovDeg)
    groundWidthM = 2.0 * telemetry.relativeAltitudeMeters * math.tan(fovRad / 2.0)
    gsd = groundWidthM / float(imgWidth)

    # Desplazamiento respecto al centro óptico en sistema cámara (x derecha, y arriba)
    dxCam = (pixelX - imgWidth / 2.0) * gsd
    dyCam = (imgHeight / 2.0 - pixelY) * gsd

    # Ajuste aproximado de escala para inclinación oblicua moderada del gimbal
    pitchOffsetDeg = abs(telemetry.gimbalPitchDeg + 90.0)
    if pitchOffsetDeg > 1.0:
        obliqueFactor = 1.0 / max(0.35, math.cos(math.radians(min(pitchOffsetDeg, 65.0))))
        dyCam *= obliqueFactor

    # Rotación por yaw horario (0°=Norte, 90°=Este): derecha del dron apunta a yaw+90°
    yawRad = math.radians(telemetry.gimbalYawDeg)
    northM = dyCam * math.cos(yawRad) - dxCam * math.sin(yawRad)
    eastM = dyCam * math.sin(yawRad) + dxCam * math.cos(yawRad)

    latRad = math.radians(telemetry.latitude)
    dLat = math.degrees(northM / EARTH_RADIUS_METERS)
    dLon = math.degrees(eastM / (EARTH_RADIUS_METERS * max(1e-6, math.cos(latRad))))

    # Incertidumbre geométrica crece con altitud e inclinación (sin DEM de ladera)
    uncertaintyM = max(1.5, telemetry.relativeAltitudeMeters * (0.04 + 0.008 * pitchOffsetDeg))
    return GeoPoint(
        latitude=telemetry.latitude + dLat,
        longitude=telemetry.longitude + dLon,
        uncertaintyRadiusMeters=round(uncertaintyM, 2),
    )


def exportConfirmedGeoJson(
    candidates: list[DetectionCandidate],
    outputPath: Path,
    onlyConfirmed: bool = True,
) -> Path:
    """Export geocoded detections to RFC 7946 GeoJSON using [longitude, latitude] ordering."""
    features = []
    for cand in candidates:
        if cand.estimatedGps is None:
            continue
        if onlyConfirmed and cand.operatorStatus != "CONFIRMED":
            continue
        features.append(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [cand.estimatedGps.longitude, cand.estimatedGps.latitude],
                },
                "properties": {
                    "candidateId": cand.candidateId,
                    "status": cand.operatorStatus,
                    "rawConfidence": round(cand.rawConfidence, 4),
                    "adjustedConfidence": round(cand.adjustedConfidence, 4),
                    "chromaticScore": (
                        round(cand.chromaticScore, 4) if cand.chromaticScore is not None else None
                    ),
                    "uncertaintyRadiusMeters": cand.estimatedGps.uncertaintyRadiusMeters,
                },
            }
        )
    payload = {"type": "FeatureCollection", "features": features}
    outputPath.parent.mkdir(parents=True, exist_ok=True)
    outputPath.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return outputPath


def exportConfirmedGpx(
    candidates: list[DetectionCandidate],
    outputPath: Path,
    onlyConfirmed: bool = True,
) -> Path:
    """Export geocoded detections to valid GPX 1.1 waypoints using (lat, lon) attributes."""
    gpx = ET.Element(
        "gpx",
        attrib={
            "version": "1.1",
            "creator": "SAR-VISION",
            "xmlns": "http://www.topografix.com/GPX/1/1",
        },
    )
    for cand in candidates:
        if cand.estimatedGps is None:
            continue
        if onlyConfirmed and cand.operatorStatus != "CONFIRMED":
            continue
        wpt = ET.SubElement(
            gpx,
            "wpt",
            attrib={
                "lat": f"{cand.estimatedGps.latitude:.7f}",
                "lon": f"{cand.estimatedGps.longitude:.7f}",
            },
        )
        name = ET.SubElement(wpt, "name")
        name.text = f"SAR-{cand.candidateId}"
        desc = ET.SubElement(wpt, "desc")
        desc.text = (
            f"conf={cand.adjustedConfidence:.2f}; "
            f"uncertainty={cand.estimatedGps.uncertaintyRadiusMeters:.1f}m"
        )

    outputPath.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(gpx).write(outputPath, encoding="utf-8", xml_declaration=True)
    return outputPath
