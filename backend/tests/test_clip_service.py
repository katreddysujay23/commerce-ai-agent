from app.services.clip_service import get_clip_service


def test_get_clip_service_is_cached() -> None:
    service_one = get_clip_service()
    service_two = get_clip_service()

    assert service_one is service_two


def test_clip_service_has_model_processor_and_device() -> None:
    service = get_clip_service()

    assert service.get_model() is not None
    assert service.get_processor() is not None
    assert service.get_device() == "cpu"