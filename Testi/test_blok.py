from playwright.sync_api import expect

from helpers import (
    click_calc_tab,
    parse_euro,
    select_dropdown,
    set_checkbox,
    set_input_value,
    switch_main_tab,
)


def test_blok_subtabs_and_ncr_calculation(app_page):
    """BLOK: switch sub-tabs, set dimensions, leaves, NCR parts, paper/cover, verify prices."""
    blok = switch_main_tab(app_page, "blok")

    for tab_id in [
        "btn-calc-tab-material",
        "btn-calc-tab-tisk",
        "btn-calc-tab-dodelava",
        "btn-calc-tab-povzetek",
        "btn-calc-tab-vse",
    ]:
        click_calc_tab(blok, tab_id)

    select_dropdown(blok, "#calc-prepared-by", "Tilen Petrič")
    set_input_value(blok, "#width", "148")
    set_input_value(blok, "#height", "210")
    set_input_value(blok, "#calc-leaves", "50")
    set_input_value(blok, "#quantity", "500")
    set_input_value(blok, "#calc-paper-weight", "80")
    set_input_value(blok, "#calc-paper-price", "1100")
    select_dropdown(blok, "#calc-machine-type-leaves", "S4")
    select_dropdown(blok, "#calc-color-front-leaves", "2")
    select_dropdown(blok, "#calc-color-back-leaves", "0")

    total_500 = parse_euro(blok.locator("#res-price-total").inner_text())
    assert total_500 > 0
    assert parse_euro(blok.locator("#res-price-leaves").inner_text()) > 0

    # Enable NCR checkbox, then change NCR parts dropdown & cover print colors
    set_checkbox(blok, "#calc-ncr-active", True)
    select_dropdown(blok, "#calc-ncr-parts", "3")
    select_dropdown(blok, "#calc-color-front-cover", "4")
    set_input_value(blok, "#calc-cardboard-weight", "300")
    set_input_value(blok, "#calc-cardboard-price", "1200")

    total_ncr = parse_euro(blok.locator("#res-price-total").inner_text())
    assert total_ncr > 0

    # Enable numeration finishing and verify finishing price updates
    before_finish = parse_euro(blok.locator("#res-price-finish").inner_text())
    set_checkbox(blok, "#f-numeracija-leaves-active", True)
    select_dropdown(blok, "#f-numeracija-leaves-sides", "1/0")
    after_finish = parse_euro(blok.locator("#res-price-finish").inner_text())
    assert after_finish > before_finish


def test_blok_basket_and_new_item_clear(app_page):
    """BLOK: add item to basket and verify Nova postavka clears fields."""
    blok = switch_main_tab(app_page, "blok")
    click_calc_tab(blok, "btn-calc-tab-vse")

    set_input_value(blok, "#calc-project-name", "Blok NCR Test")
    set_input_value(blok, "#width", "210")
    set_input_value(blok, "#height", "297")
    set_input_value(blok, "#calc-leaves", "25")
    set_input_value(blok, "#quantity", "300")
    set_input_value(blok, "#calc-paper-weight", "80")
    set_input_value(blok, "#calc-paper-price", "1050")

    blok.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(blok.locator("#basket-items-list")).to_contain_text("Blok NCR Test")

    app_page.on("dialog", lambda d: d.accept())
    blok.locator("#btn-new-item-same-quote-inline").click()
    expect(blok.locator("#calc-project-name")).to_have_value("")
    expect(blok.locator("#quantity")).to_have_value("")


def test_blok_basket_preserves_edited_dn_per_item(app_page):
    """BLOK: switching basket items preserves each item's edited DN HTML."""
    blok = switch_main_tab(app_page, "blok")
    click_calc_tab(blok, "btn-calc-tab-vse")
    body = blok.locator("body")

    set_input_value(blok, "#calc-project-name", "Blok A")
    set_input_value(blok, "#width", "210")
    set_input_value(blok, "#height", "297")
    set_input_value(blok, "#calc-leaves", "25")
    set_input_value(blok, "#quantity", "300")
    set_input_value(blok, "#calc-paper-weight", "80")
    set_input_value(blok, "#calc-paper-price", "1050")
    blok.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(blok.locator("#basket-items-list")).to_contain_text("Blok A")
    assert body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_BLOK_A</div>')") is True

    set_input_value(blok, "#calc-project-name", "Blok B")
    set_input_value(blok, "#quantity", "600")
    blok.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(blok.locator("#basket-items-list")).to_contain_text("Blok B")
    assert body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_BLOK_B</div>')") is True

    ids = body.evaluate("""() => {
        const list = JSON.parse(localStorage.getItem('petric_quote_basket') || '[]');
        return {
            a: (list.find(x => x.name === 'Blok A') || {}).id,
            b: (list.find(x => x.name === 'Blok B') || {}).id
        };
    }""")
    body.evaluate(f"() => loadBasketCalculation({ids['a']!r})")
    assert "DN_BLOK_A" in body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_BLOK_B" not in body.evaluate("() => g_editedWorkOrderHTML")

    body.evaluate(f"() => loadBasketCalculation({ids['b']!r})")
    assert "DN_BLOK_B" in body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_BLOK_A" not in body.evaluate("() => g_editedWorkOrderHTML")
