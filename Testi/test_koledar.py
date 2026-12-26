from playwright.sync_api import expect

from helpers import (
    click_calc_tab,
    parse_euro,
    select_dropdown,
    set_input_value,
    switch_main_tab,
)


def test_koledar_presets_dropdowns_and_summary(app_page):
    """KOLEDARJI: test sub-tabs, calendar presets, podkarton/spiral/hanger dropdowns, summary."""
    koledar = switch_main_tab(app_page, "koledar")

    for tab_id in [
        "btn-calc-tab-tisk",
        "btn-calc-tab-dodelava",
        "btn-calc-tab-ponudba",
        "btn-calc-tab-vse",
    ]:
        click_calc_tab(koledar, tab_id)

    select_dropdown(koledar, "#cal-preset", "13_A3")
    expect(koledar.locator("#cal-width")).to_have_value("297")
    expect(koledar.locator("#cal-height")).to_have_value("420")

    select_dropdown(koledar, "#cal-preset", "13_namizni")
    expect(koledar.locator("#cal-width")).to_have_value("300")
    expect(koledar.locator("#cal-height")).to_have_value("150")

    select_dropdown(koledar, "#cal-preset", "13_A3")
    set_input_value(koledar, "#proj-quantities", "500")
    select_dropdown(koledar, "#print-tech", "S8")
    select_dropdown(koledar, "#cal-colors-front", "4")
    select_dropdown(koledar, "#cal-colors-back", "0")
    select_dropdown(koledar, "#podkarton-type", "tisk_razrez")
    select_dropdown(koledar, "#spirala-size", "3/8")

    expect(koledar.locator("#summary-cards .sum-card").first).to_be_visible()
    quick_1 = parse_euro(koledar.locator("#quick-total-display").inner_text())
    assert quick_1 > 0

    # Changing quantity and margin updates quick total
    set_input_value(koledar, "#proj-quantities", "1500")
    set_input_value(koledar, "#proj-margin", "25")
    quick_2 = parse_euro(koledar.locator("#quick-total-display").inner_text())
    assert quick_2 > quick_1
