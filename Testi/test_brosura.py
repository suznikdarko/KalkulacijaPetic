from playwright.sync_api import expect

from helpers import (
    click_calc_tab,
    parse_euro,
    select_dropdown,
    set_checkbox,
    set_input_value,
    switch_main_tab,
)


def test_brosura_subtabs_dropdowns_and_pricing(app_page):
    """BROŠURA: test sub-tabs, open/closed dimensions, pages, signatures, lamination, pricing."""
    brosura = switch_main_tab(app_page, "brosura")

    for tab_id in [
        "btn-calc-tab-material",
        "btn-calc-tab-tisk",
        "btn-calc-tab-dodelava",
        "btn-calc-tab-povzetek",
        "btn-calc-tab-vse",
    ]:
        click_calc_tab(brosura, tab_id)

    select_dropdown(brosura, "#calc-order-type", "NOVO")
    set_input_value(brosura, "#closed-width", "210")
    set_input_value(brosura, "#closed-height", "297")
    set_input_value(brosura, "#calc-leaves", "16")
    set_input_value(brosura, "#quantity", "1000")
    set_input_value(brosura, "#calc-paper-weight", "135")
    set_input_value(brosura, "#calc-paper-price", "1200")
    set_input_value(brosura, "#closed-calc-cover-w", "210")
    set_input_value(brosura, "#closed-calc-cover-h", "297")
    set_input_value(brosura, "#calc-cover-pages", "4")
    set_input_value(brosura, "#calc-cover-qty", "1000")
    set_input_value(brosura, "#calc-cardboard-weight", "250")
    set_input_value(brosura, "#calc-cardboard-price", "1250")

    select_dropdown(brosura, "#calc-machine-type-leaves", "S8")
    select_dropdown(brosura, "#calc-color-front-leaves", "4")
    select_dropdown(brosura, "#calc-color-back-leaves", "4")
    select_dropdown(brosura, "#calc-machine-type-cover", "S4")
    select_dropdown(brosura, "#calc-color-front-cover", "4")
    select_dropdown(brosura, "#calc-color-back-cover", "4")

    price_1000 = parse_euro(brosura.locator("#res-price-total").inner_text())
    assert price_1000 > 0
    assert parse_euro(brosura.locator("#res-sheets-leaves-net").inner_text()) > 0
    assert parse_euro(brosura.locator("#res-sheets-cover-net").inner_text()) > 0

    # Lamination dropdowns
    before_finish = parse_euro(brosura.locator("#res-price-finish").inner_text())
    set_checkbox(brosura, "#f-lam-active", True)
    select_dropdown(brosura, "#f-lam-type", "mat")
    select_dropdown(brosura, "#f-lam-sides", "1")
    after_lam = parse_euro(brosura.locator("#res-price-finish").inner_text())
    assert after_lam > before_finish

    # Paper pack toggle & margin change
    set_checkbox(brosura, "#calc-paper-pack-enabled-leaves", True)
    select_dropdown(brosura, "#calc-paper-pack-size-leaves", "250")
    set_input_value(brosura, "#calc-margin", "20")
    price_margin = parse_euro(brosura.locator("#res-price-total").inner_text())
    assert price_margin > 0


def test_brosura_basket_and_new_item(app_page):
    """BROŠURA: add calculation to basket and verify Nova postavka clears fields."""
    brosura = switch_main_tab(app_page, "brosura")
    click_calc_tab(brosura, "btn-calc-tab-vse")

    set_input_value(brosura, "#calc-project-name", "Katalog A4 16str")
    set_input_value(brosura, "#closed-width", "210")
    set_input_value(brosura, "#closed-height", "297")
    set_input_value(brosura, "#calc-leaves", "16")
    set_input_value(brosura, "#quantity", "500")
    set_input_value(brosura, "#calc-paper-weight", "130")
    set_input_value(brosura, "#calc-paper-price", "1150")

    brosura.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(brosura.locator("#basket-items-list")).to_contain_text("Katalog A4 16str")

    app_page.on("dialog", lambda d: d.accept())
    brosura.locator("#btn-new-item-same-quote-inline").click()
    expect(brosura.locator("#calc-project-name")).to_have_value("")
    expect(brosura.locator("#quantity")).to_have_value("")
