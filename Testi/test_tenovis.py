from playwright.sync_api import expect

from helpers import (
    click_calc_tab,
    parse_euro,
    select_dropdown,
    set_checkbox,
    set_input_value,
    switch_main_tab,
)


def test_tenovis_presets_dropdowns_and_calculation(app_page):
    """TENOVIS: select dimension preset, verify width/height update, test machine/colors/finishing."""
    tenovis = switch_main_tab(app_page, "tenovis")

    for tab_id in [
        "btn-calc-tab-papir-plosce",
        "btn-calc-tab-tisk-stroj",
        "btn-calc-tab-dodelava",
        "btn-calc-tab-povzetek",
        "btn-calc-tab-vse",
    ]:
        click_calc_tab(tenovis, tab_id)

    # Select dimension preset and verify width/height auto-populate
    select_dropdown(tenovis, "#calc-dim-presets", "272x149")
    expect(tenovis.locator("#width")).to_have_value("272")
    expect(tenovis.locator("#height")).to_have_value("149")

    set_input_value(tenovis, "#quantity", "5000")
    set_input_value(tenovis, "#calc-paper-weight", "90")
    set_input_value(tenovis, "#calc-paper-price", "1300")
    select_dropdown(tenovis, "#calc-paper-unit", "ton")

    select_dropdown(tenovis, "#calc-machine-type", "S8")
    select_dropdown(tenovis, "#machine-format", "B2")
    select_dropdown(tenovis, "#calc-machine-type", "S4")
    select_dropdown(tenovis, "#calc-color-front", "4")
    select_dropdown(tenovis, "#calc-color-back", "4")

    price_1 = parse_euro(tenovis.locator("#res-price-total").inner_text())
    assert price_1 > 0
    assert parse_euro(tenovis.locator("#res-sheets-needed").inner_text()) > 0

    # Toggle folding finishing & folds dropdown
    before_finish = parse_euro(tenovis.locator("#res-price-finish").inner_text())
    set_checkbox(tenovis, "#f-zgibanje-active", True)
    select_dropdown(tenovis, "#f-zgibanje-folds", "3")
    after_finish = parse_euro(tenovis.locator("#res-price-finish").inner_text())
    assert after_finish > before_finish

    # Test mutation dropdown & obrat checkbox
    select_dropdown(tenovis, "#calc-mut-type", "Mutacija po prvi strani (1/0)")
    set_checkbox(tenovis, "#calc-is-obrat", True)
    assert parse_euro(tenovis.locator("#res-price-total").inner_text()) > 0


def test_tenovis_basket_and_new_item_clears_fields(app_page):
    """TENOVIS: verify adding to basket and clicking Nova postavka clears inputs."""
    tenovis = switch_main_tab(app_page, "tenovis")
    click_calc_tab(tenovis, "btn-calc-tab-vse")

    set_input_value(tenovis, "#calc-project-name", "Tenovis Navodilo")
    select_dropdown(tenovis, "#calc-dim-presets", "398x149")
    set_input_value(tenovis, "#quantity", "2500")
    set_input_value(tenovis, "#calc-paper-weight", "80")
    set_input_value(tenovis, "#calc-paper-price", "1250")

    tenovis.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(tenovis.locator("#basket-items-list")).to_contain_text("Tenovis Navodilo")

    app_page.on("dialog", lambda d: d.accept())
    tenovis.locator("#btn-new-item-same-quote-inline").click()
    expect(tenovis.locator("#calc-project-name")).to_have_value("")
    expect(tenovis.locator("#quantity")).to_have_value("")
    # Only one DN button should exist (no duplicate DN (ČB TEST))
    expect(tenovis.locator('button:has-text("DN (ČB TEST)")')).to_have_count(0)
    expect(tenovis.locator('button[onclick*="printWorkOrderCB"]')).to_have_count(2)
