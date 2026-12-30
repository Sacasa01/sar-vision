"""Pydantic data contracts shared across all SAR-VISION modules."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

SplitName = Literal["train", "val", "test"]
OperatorStatus = Literal["PENDING", "CONFIRMED", "REJECTED"]


class BoundingBox(BaseModel):
    """Axis-aligned bounding box in absolute pixel coordinates (xyxy)."""

    model_config = ConfigDict(frozen=True)

    x1: float = Field(ge=0.0)
    y1: float = Field(ge=0.0)
    x2: float = Field(ge=0.0)
    y2: float = Field(ge=0.0)

    @model_validator(mode="after")
    def validateOrdering(self) -> BoundingBox:
        if self.x2 <= self.x1 or self.y2 <= self.y1:
            raise ValueError(f"Invalid bounding box ordering: {self}")
        return self

    @property
    def width(self) -> float:
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        return self.y2 - self.y1

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def scalePx(self) -> float:
        """Characteristic target size sqrt(w * h) in pixels."""
        return self.area ** 0.5

    @property
    def center(self) -> tuple[float, float]:
        return ((self.x1 + self.x2) / 2.0, (self.y1 + self.y2) / 2.0)

    def asTuple(self) -> tuple[float, float, float, float]:
        return (self.x1, self.y1, self.x2, self.y2)


class GeoPoint(BaseModel):
    """WGS84 geographic coordinate with estimated ground uncertainty."""

    model_config = ConfigDict(frozen=True)

    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    uncertaintyRadiusMeters: float = Field(ge=0.0, default=0.0)


class DetectionCandidate(BaseModel):
    """Single human detection candidate produced by any detector backend."""

    candidateId: str
    bboxXyxy: tuple[float, float, float, float]
    rawConfidence: float = Field(ge=0.0, le=1.0)
    adjustedConfidence: float = Field(ge=0.0, le=1.0)
    chromaticSpace: str | None = None
    chromaticScore: float | None = Field(default=None, ge=0.0, le=1.0)
    alphaBonus: float = Field(default=0.0, ge=0.0, le=1.0)
    estimatedGps: GeoPoint | None = None
    operatorStatus: OperatorStatus = "PENDING"
    classId: int = 0
    className: str = "person"

    @property
    def box(self) -> BoundingBox:
        x1, y1, x2, y2 = self.bboxXyxy
        return BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2)


class SplitEntry(BaseModel):
    """Immutable record describing one image inside the frozen split manifest."""

    model_config = ConfigDict(frozen=True)

    relativePath: str
    filename: str
    split: SplitName
    groupKey: str
    sha256: str = Field(min_length=64, max_length=64)
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    numPersons: int = Field(ge=0)
    annotationPath: str | None = None
    sourcePartition: str


class SplitsManifest(BaseModel):
    """Frozen dataset partition manifest ensuring zero leakage across splits."""

    model_config = ConfigDict(frozen=True)

    datasetName: str = "HERIDAL"
    sourceDoi: str = "10.5281/zenodo.5662351"
    seed: int = 42
    valRatioOfTrain: float = 0.175
    entries: list[SplitEntry]


class TimingBreakdown(BaseModel):
    """Synchronous latency breakdown in milliseconds per image."""

    ioDecodeMs: float = 0.0
    slicingMs: float = 0.0
    gpuForwardMs: float = 0.0
    nmsMergeMs: float = 0.0
    totalMs: float = 0.0


class MetricWithCI(BaseModel):
    """Point estimate with 95% bootstrap confidence interval."""

    mean: float
    ciLow: float
    ciHigh: float


class BenchmarkRecord(BaseModel):
    """Immutable evaluation summary saved as JSON for each experiment run."""

    runId: str
    experimentName: str
    timestampUtc: str
    gitCommit: str
    seed: int
    split: SplitName
    modelName: str
    detectorMode: str
    imgSize: int
    tileSize: int | None = None
    tileOverlap: float | None = None
    postprocessType: str | None = None
    confThreshold: float
    iouThreshold: float
    hardwareGpu: str
    pythonVersion: str
    torchVersion: str
    ultralyticsVersion: str
    sahiVersion: str
    numImages: int
    numPositiveImages: int
    numEmptyImages: int
    numGroundTruthBoxes: int
    precision: float
    recall: float
    f1Score: float
    map50: float
    map50_95: float
    falsePositivesPerImage: float
    avgFps: float
    meanTotalMs: float
    peakVramMb: float
    recallByScalePx: dict[str, float] = Field(default_factory=dict)
    bootstrapCi95: dict[str, MetricWithCI] = Field(default_factory=dict)
    meanTiming: TimingBreakdown = Field(default_factory=TimingBreakdown)
    notes: str = ""
