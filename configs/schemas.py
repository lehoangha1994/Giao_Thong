"""Kiểm tra cấu hình trước khi mở video hoặc nạp mô hình.

Camera dùng pixel trên đúng độ phân giải khai báo. Ngưỡng khoảng cách của bản
khung cũng dùng pixel; chưa có hiệu chỉnh để suy ra mét hoặc tốc độ.
"""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator, model_validator

Point = tuple[float, float]
VehicleClass = Literal["motorcycle", "car", "bus", "truck"]


class ConfigRecord(BaseModel):
    """Từ chối khóa viết sai và số NaN/vô cực trong mọi cấu hình con."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


def _nonzero_vector(vector: Point) -> Point:
    """Chặn hướng rỗng vì không thể dùng để suy ra chiều di chuyển."""
    if vector == (0.0, 0.0):
        raise ValueError("Vector hướng phải khác (0, 0).")
    return vector


def _valid_polygon(points: list[Point]) -> list[Point]:
    """Kiểm tra đa giác có đủ đỉnh khác nhau và diện tích khác không."""
    if len(set(points)) < 3:
        raise ValueError("Đa giác phải có ít nhất ba đỉnh khác nhau.")
    area_twice = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    if abs(area_twice) <= 1e-9:
        raise ValueError("Đa giác phải có diện tích khác không.")
    return points


class AppInfo(ConfigRecord):
    """Thông tin nhận diện ứng dụng và mức nhật ký mặc định."""

    name: str = "AI Based Intelligent Traffic Monitoring and Analysis System"
    version: str = "0.2.0"
    env: Literal["development", "testing", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"


class EvidenceConfig(ConfigRecord):
    """Khoảng thời gian nguồn cần giữ khi triển khai bộ dựng bằng chứng."""

    clip_pre_seconds: float = Field(default=3.0, ge=0)
    clip_post_seconds: float = Field(default=4.0, ge=0)
    save_annotated_image: bool = True
    save_crop_image: bool = True


class PipelineConfig(ConfigRecord):
    """Tham số suy luận; tracker iou phản ánh thuật toán hiện có."""

    default_device: str = "cpu"
    model_path: Path = Path("storage/models/yolov8n.pt")
    tracker_type: Literal["iou"] = "iou"
    sampling_stride: int = Field(default=1, ge=1)
    max_concurrent_runs: int = Field(default=1, ge=1)
    frame_buffer_size: int = Field(default=150, ge=1)
    detection_conf_threshold: float = Field(default=0.35, ge=0, le=1)
    tracking_lost_buffer: int = Field(default=30, ge=0)
    evidence: EvidenceConfig = Field(default_factory=EvidenceConfig)


class StorageConfig(ConfigRecord):
    """Đường dẫn kho dữ liệu; loader chuyển về đường dẫn tuyệt đối."""

    root_dir: Path = Path("storage")
    runs_dir: Path | None = None
    models_dir: Path | None = None


class ApiConfig(ConfigRecord):
    """Thông tin chạy API; bí mật không đi vào bản snapshot cấu hình."""

    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    secret_key: SecretStr | None = Field(default=None, exclude=True)


class AppConfig(ConfigRecord):
    """Cấu hình đã hợp nhất dùng chung cho CLI, worker và backend."""

    app: AppInfo = Field(default_factory=AppInfo)
    pipeline: PipelineConfig = Field(default_factory=PipelineConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    api: ApiConfig = Field(default_factory=ApiConfig)
    # DSN có thể chứa mật khẩu PostgreSQL; chỉ dùng kết nối, không ghi snapshot.
    database_url: str = Field(default="sqlite:///./storage/traffic_ai.db", min_length=1, exclude=True)


class Resolution(ConfigRecord):
    """Kích thước ảnh làm chuẩn để diễn giải các tọa độ camera."""

    width: int = Field(gt=0)
    height: int = Field(gt=0)


class RoiPolygon(ConfigRecord):
    """Vùng quan tâm trong ảnh, có mã riêng để liên kết cấu hình."""

    id: str = Field(min_length=1)
    name: str = ""
    points: list[Point] = Field(min_length=3)

    _check_polygon = field_validator("points")(_valid_polygon)


class LineSegment(ConfigRecord):
    """Hai đầu của đoạn vạch hữu hạn; hai điểm phải khác nhau."""

    p1: Point
    p2: Point

    @model_validator(mode="after")
    def validate_endpoints(self) -> "LineSegment":
        """Ngăn đoạn vạch dài bằng không trước khi tính giao cắt."""
        if self.p1 == self.p2:
            raise ValueError("Hai đầu đoạn vạch phải khác nhau.")
        return self


class CountingLine(ConfigRecord):
    """Vạch đếm và hướng inbound mong muốn trong hệ tọa độ ảnh."""

    id: str = Field(min_length=1)
    name: str = ""
    line_segment: LineSegment
    direction_vector: Point
    applied_classes: list[VehicleClass] = Field(
        default_factory=lambda: ["motorcycle", "car", "bus", "truck"], min_length=1
    )

    _check_direction = field_validator("direction_vector")(_nonzero_vector)


class TrafficLightConfig(ConfigRecord):
    """Vùng đèn và các vạch chịu tác động của tín hiệu đó."""

    id: str = Field(min_length=1)
    name: str = ""
    roi_bbox: tuple[float, float, float, float]
    applied_counting_lines: list[str] = Field(min_length=1)


class WrongWayZone(ConfigRecord):
    """Vùng một chiều với ngưỡng pixel, chưa quy đổi sang mét."""

    id: str = Field(min_length=1)
    name: str = ""
    allowed_direction_vector: Point
    angle_tolerance_degrees: float = Field(default=45.0, ge=0, lt=180)
    min_distance_pixels: float = Field(default=80.0, gt=0)
    min_duration_seconds: float = Field(default=1.5, gt=0)
    polygon: list[Point] = Field(min_length=3)

    _check_direction = field_validator("allowed_direction_vector")(_nonzero_vector)
    _check_polygon = field_validator("polygon")(_valid_polygon)


class CameraConfig(ConfigRecord):
    """Cấu hình camera có phiên bản, kiểm tra tọa độ và liên kết ID."""

    camera_id: str = Field(min_length=1)
    camera_name: str = ""
    version: int = Field(default=1, ge=1)
    coordinate_system: Literal["pixel_xyxy"] = "pixel_xyxy"
    resolution: Resolution
    fps: float = Field(gt=0)
    roi_polygons: list[RoiPolygon] = Field(default_factory=list)
    counting_lines: list[CountingLine] = Field(default_factory=list)
    traffic_lights: list[TrafficLightConfig] = Field(default_factory=list)
    wrong_way_zones: list[WrongWayZone] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_geometry_and_references(self) -> "CameraConfig":
        """Từ chối vùng ngoài ảnh, ID trùng và đèn trỏ đến vạch không có."""
        for group in (self.roi_polygons, self.counting_lines, self.traffic_lights, self.wrong_way_zones):
            ids = [item.id for item in group]
            if len(ids) != len(set(ids)):
                raise ValueError("ID phải duy nhất trong từng nhóm cấu hình camera.")

        points: list[Point] = []
        for roi in self.roi_polygons:
            points.extend(roi.points)
        for line in self.counting_lines:
            points.extend((line.line_segment.p1, line.line_segment.p2))
        for zone in self.wrong_way_zones:
            points.extend(zone.polygon)

        line_ids = {line.id for line in self.counting_lines}
        for light in self.traffic_lights:
            x1, y1, x2, y2 = light.roi_bbox
            if x1 >= x2 or y1 >= y2:
                raise ValueError("ROI đèn phải có x1 < x2 và y1 < y2.")
            points.extend(((x1, y1), (x2, y2)))
            if not set(light.applied_counting_lines).issubset(line_ids):
                raise ValueError(f"Đèn '{light.id}' tham chiếu vạch không tồn tại.")

        # Bbox dùng khoảng nửa mở nên biên cuối có thể bằng width/height.
        if any(not (0 <= x <= self.resolution.width and 0 <= y <= self.resolution.height) for x, y in points):
            raise ValueError("Tọa độ camera nằm ngoài độ phân giải đã khai báo.")
        return self
