"""Test khối 9 Mô hình đang chạy (module A, P7-A2; tên file theo docs/12 chốt 72)."""

from streamlit.testing.v1 import AppTest


def _app() -> None:
    """Script chạy riêng khối 9: khởi tạo state như app.py rồi vẽ khối."""
    from app_ui import model_info, state

    state.init_state()
    model_info.render()


def _run(decay: float | None = None) -> AppTest:
    at = AppTest.from_function(_app, default_timeout=60)
    if decay is not None:
        at.session_state["decay"] = decay  # đặt trước khi chạy; init_state không ghi đè
    return at.run()


def _markdown_text(at: AppTest) -> str:
    return "\n".join(m.value for m in at.markdown)


def test_model_info_renders():
    at = _run()
    assert not at.exception
    assert len(at.latex) >= 6


def test_model_info_in_open_expander():
    # Khối 9 có tab "Mô hình" riêng từ #60 nên expander mở sẵn (leader chốt trong review PR #63)
    at = _run()
    assert len(at.expander) == 1
    assert at.expander[0].proto.expanded is True
    assert at.subheader[0].value == "Mô hình đang chạy"


def test_model_info_latex_ascii():
    at = _run()
    for x in at.latex:
        assert x.value.isascii(), x.value


def test_model_info_sections():
    text = _markdown_text(_run())
    for phrase in ["Công thức", "Biến", r"A\*", "ABC", "Tự động", "admissible", "(2.2)"]:
        assert phrase in text, phrase
    order = [text.index(p) for p in ["Công thức", "**Biến", r"**A\*", "**ABC", "**Tự động"]]
    assert order == sorted(order)


def test_model_info_limits_and_params_text():
    # Số giới hạn theo docs/12 chốt 33 (nhân 10 lần, đếm nút sinh ra), không phải số cũ trong thân issue.
    text = _markdown_text(_run())
    assert "nút sinh ra" in text
    assert "SN = 20" in text and "limit = 40" in text and "MCN = 150" in text


def test_model_info_u_example():
    at = _run(decay=0.6)
    captions = [c.value for c in at.caption]
    assert any("u(0,5) = 0,5; u(1) = 1; u(1,5) = 1,3; u(2) = 1,6; u(2,5) = 1,78" in c for c in captions)
    assert any(c.startswith("Với r = 0,6:") for c in captions)


def test_model_info_u_example_follows_decay():
    at = _run(decay=0.8)
    captions = [c.value for c in at.caption]
    assert any("u(1,5) = 1,4; u(2) = 1,8; u(2,5) = 2,12" in c for c in captions)
    assert not any("u(2,5) = 1,78" in c for c in captions)


def test_format_num2():
    from app_ui.model_info import format_num2

    assert format_num2(1.3) == "1,3"
    assert format_num2(1.78) == "1,78"
    assert format_num2(1) == "1"
    assert format_num2(1 + 0.7 * 0.5) == "1,35"  # u(1,5) với r = 0,7
    assert format_num2(1.625) == "1,63"  # làm tròn nửa lên
