"""Script kiểm tra môi trường: chỉ đọc, báo lỗi rõ và trả mã thoát đúng."""

from pathlib import Path

from scripts import check_env


def test_sample_camera_config_passes_and_no_blocking_failure():
    """Môi trường test phải đạt mọi mục bắt buộc với cấu hình camera mẫu."""
    checks = check_env.run_checks(Path("configs/camera_templates/intersection_sample.yaml"))
    by_name = {check.name: check for check in checks}
    assert by_name["camera_config"].level == "ok"
    assert by_name["app_config"].level == "ok"
    assert by_name["python"].level == "ok"


def test_invalid_camera_config_returns_exit_code_1(tmp_path, capsys):
    """Cấu hình camera hỏng là lỗi chặn, không chỉ là cảnh báo."""
    broken = tmp_path / "broken.yaml"
    broken.write_text("camera_id: ''\n", encoding="utf-8")
    assert check_env.main(["--camera-config", str(broken)]) == 1
    assert "[FAIL] camera_config" in capsys.readouterr().out


def test_missing_optional_package_is_only_a_warning(monkeypatch):
    """Thiếu torch/ultralytics không chặn test hay API."""
    monkeypatch.setattr(check_env, "PACKAGES", (("khong-ton-tai-pkg", "khong_ton_tai", False),))
    (result,) = check_env.check_packages()
    assert result.level == "warn"
