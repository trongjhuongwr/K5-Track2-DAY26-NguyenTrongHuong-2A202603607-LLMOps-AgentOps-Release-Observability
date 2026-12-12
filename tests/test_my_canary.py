"""Unit tests tự viết cho Bonus B1: StickyRouter giữ nguyên cohort theo session."""

from lab.canary import StickyRouter


def _find_session_in_bucket_range(router: StickyRouter, low: int, high: int, prefix: str = "sess") -> str:
    i = 0
    while True:
        sid = f"{prefix}-{i}"
        if low <= router.bucket(sid) < high:
            return sid
        i += 1


def test_sticky_cohort_across_canary_ramp_up():
    """Session đã gán 'stable' ở 5% KHÔNG được chuyển sang 'canary' khi tăng tỉ lệ lên 25% rồi 50%.

    Test này sẽ FAIL nếu assign() bốc thăm lại theo canary_percent ở mỗi lượt.
    """
    router = StickyRouter(salt="logix")
    mid_session = _find_session_in_bucket_range(router, 5, 25, prefix="ticket")

    router.set_percent(5)
    assert router.assign(mid_session) == "stable"

    router.set_percent(25)
    assert router.assign(mid_session) == "stable"

    router.set_percent(50)
    assert router.assign(mid_session) == "stable"

    # Session mới trong cùng bucket [5, 25) ở thời điểm 25%/50% thì được vào canary
    new_mid_session = _find_session_in_bucket_range(router, 5, 25, prefix="new-ticket")
    assert router.assign(new_mid_session) == "canary"


def test_abort_drains_existing_canary_and_routes_new_to_stable():
    """abort() đặt canary_percent=0, trả về danh sách canary đang mở (đã sort), và giữ session cũ sticky."""
    router = StickyRouter(salt="logix")
    router.set_percent(50)

    c1 = _find_session_in_bucket_range(router, 0, 50, prefix="c-b")
    c2 = _find_session_in_bucket_range(router, 0, 50, prefix="c-a")
    s1 = _find_session_in_bucket_range(router, 50, 100, prefix="s-1")

    assert router.assign(c1) == "canary"
    assert router.assign(c2) == "canary"
    assert router.assign(s1) == "stable"

    active_canary = router.abort()
    assert router.aborted is True
    assert router.canary_percent == 0
    assert active_canary == sorted([c1, c2])

    # Session canary đang mở vẫn giữ nguyên cohort để drain có kiểm soát
    assert router.assign(c1) == "canary"
    assert router.assign(c2) == "canary"

    # Session mới (kể cả bucket < 50) phải đi stable sau abort
    c_new = _find_session_in_bucket_range(router, 0, 10, prefix="c-after-abort")
    assert router.assign(c_new) == "stable"


def test_end_session_releases_assignment():
    """Sau khi đóng session, assignment được giải phóng để lần sau gán lại theo cấu hình mới."""
    router = StickyRouter(salt="logix")
    sid = _find_session_in_bucket_range(router, 10, 40, prefix="reopen")

    router.set_percent(5)
    assert router.assign(sid) == "stable"

    router.end_session(sid)
    router.set_percent(50)
    assert router.assign(sid) == "canary"
