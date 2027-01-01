import pytest
from playwright.sync_api import expect

from helpers import click_calc_tab, set_input_value, switch_main_tab


@pytest.mark.parametrize(
    "tab,qty_selector",
    [
        ("brosura", "#quantity"),
        ("blok", "#quantity"),
        ("etikete", "#quantity"),
        ("kuverte", "#calc-quantities"),
        ("tenovis", "#quantity"),
    ],
)
def test_per_qty_margin_inputs_across_calculators(app_page, tab, qty_selector):
    """Verify per-quantity margin UI and getEffectiveMargin() work in all *2.html calculators."""
    frame = switch_main_tab(app_page, tab)
    click_calc_tab(frame, "btn-calc-tab-vse")
    body = frame.locator("body")

    set_input_value(frame, qty_selector, "500, 1000, 2000")
    set_input_value(frame, "#calc-margin", "5")
    body.evaluate("() => window.renderPerQtyMarginInputs(true)")

    cont = frame.locator("#per-qty-margin-container")
    expect(cont).to_be_visible()
    inputs = cont.locator(".per-qty-margin-input")
    expect(inputs).to_have_count(3)

    inputs.nth(0).fill("12")
    inputs.nth(0).dispatch_event("change")
    inputs.nth(2).fill("25")
    inputs.nth(2).dispatch_event("change")

    assert body.evaluate("() => window.getEffectiveMargin(0)") == 12
    assert body.evaluate("() => window.getEffectiveMargin(1)") == 5  # empty falls back to #calc-margin
    assert body.evaluate("() => window.getEffectiveMargin(2)") == 25

    set_input_value(frame, qty_selector, "500")
    body.evaluate("() => window.renderPerQtyMarginInputs(true)")
    expect(cont).to_be_hidden()


@pytest.mark.parametrize(
    "tab,qty_selector,dn_fn",
    [
        ("pola", "#quantity", "printWorkOrder"),
        ("brosura", "#quantity", "printWorkOrder"),
        ("blok", "#quantity", "printWorkOrder"),
        ("etikete", "#quantity", "printWorkOrder"),
        ("kuverte", "#calc-quantities", "printWorkOrder"),
        ("tenovis", "#quantity", "printWorkOrderCB"),
    ],
)
def test_dn_qty_picker_modal_and_restore(app_page, tab, qty_selector, dn_fn):
    """Clicking D. NALOG with multiple quantities opens picker, uses chosen qty+margin, and restores quote."""
    frame = switch_main_tab(app_page, tab)
    click_calc_tab(frame, "btn-calc-tab-vse")
    body = frame.locator("body")

    set_input_value(frame, qty_selector, "500, 1000, 2000")
    set_input_value(frame, "#calc-margin", "5")
    body.evaluate("() => window.renderPerQtyMarginInputs(true)")
    inputs = frame.locator("#per-qty-margin-container .per-qty-margin-input")
    inputs.nth(1).fill("22")
    inputs.nth(1).dispatch_event("change")

    # Wait briefly for wrapper registration if needed, then verify picker opens
    body.evaluate(f"""() => {{
        window.__dnCaptured = null;
        window.openDnQtyPicker(function() {{
            const qEl = document.querySelector('{qty_selector}');
            const mEl = document.querySelector('#calc-margin');
            window.__dnCaptured = {{ qty: qEl ? qEl.value : '', margin: mEl ? mEl.value : '' }};
        }}, [500, 1000, 2000]);
    }}""")

    overlay = frame.locator("#dn-qty-picker-overlay")
    expect(overlay).to_be_visible()
    btns = overlay.locator(".dn-qty-picker-btn")
    expect(btns).to_have_count(3)
    expect(btns.nth(1)).to_contain_text("1")
    expect(btns.nth(1)).to_contain_text("22%")

    # Simulate stale saved DN for 200 kos; picking 1.000 kos MUST clear it and regenerate fresh DN
    body.evaluate("() => { g_editedWorkOrderHTML = '<div>200 kos</div>'; }")

    # Pick middle quantity (1000 kos)
    btns.nth(1).click()
    expect(overlay).to_be_hidden()

    captured = body.evaluate("() => window.__dnCaptured")
    assert captured == {"qty": "1000", "margin": "22"}
    assert body.evaluate("() => g_editedWorkOrderHTML") == ""

    # Quote inputs MUST be restored intact (pola2/TENOVIS2 auto-format thousands with '.')
    assert frame.locator(qty_selector).input_value().replace(".", "") == "500, 1000, 2000"
    assert frame.locator("#calc-margin").input_value() == "5"
    assert body.evaluate("() => typeof window.openDnQtyPicker === 'function'") is True
    assert body.evaluate(f"() => !!(window.{dn_fn} && window.{dn_fn}._dnQtyPickerWrapped)") is True


@pytest.mark.parametrize("tab", ["brosura", "blok", "etikete", "kuverte", "tenovis"])
def test_nova_postavka_clears_margin_and_dn_fields(app_page, tab):
    """Nova postavka must clear margin, per-qty margins, minus-price, notes, and item DN fields."""
    frame = switch_main_tab(app_page, tab)
    body = frame.locator("body")
    body.evaluate("""() => {
        const setV = (id, v) => { const el = document.getElementById(id); if (el) el.value = v; };
        const setC = (id, v) => { const el = document.getElementById(id); if (el) el.checked = v; };
        setV('calc-margin', '25');
        setC('calc-minus-price', true);
        setV('calc-notes', 'Stara opomba');
        setV('calc-dn-number', '1999/26');
        setV('calc-dn-packaging', 'v škatle');
        setC('calc-dn-urgent', true);
        if (typeof window.setPerQtyMargins === 'function') window.setPerQtyMargins({ '0': '10', '1': '20' });
        window.g_selectedDnQtyIndex = 1;
    }""")
    app_page.on("dialog", lambda d: d.accept())
    body.evaluate("() => clearForNextItemInSameQuote()")
    assert frame.locator("#calc-margin").input_value() == "0"
    assert body.evaluate("() => Object.keys(window.g_perQtyMargins || {}).length") == 0
    assert body.evaluate("() => window.g_selectedDnQtyIndex") is None
    assert body.evaluate("() => { const el = document.getElementById('calc-dn-number'); return el ? el.value : ''; }") == ""
    assert body.evaluate("() => { const el = document.getElementById('calc-notes'); return el ? el.value : ''; }") == ""
    assert body.evaluate("() => { const el = document.getElementById('calc-dn-urgent'); return el ? el.checked : false; }") is False

