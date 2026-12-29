from playwright.sync_api import expect

from helpers import (
    click_calc_tab,
    parse_euro,
    select_dropdown,
    set_checkbox,
    set_input_value,
    switch_main_tab,
)


def test_etikete_grain_dropdowns_and_pricing(app_page):
    """ETIKETE: switch sub-tabs, test grain/format/machine/colors/finishing and verify price updates."""
    etikete = switch_main_tab(app_page, "etikete")

    for tab_id in [
        "btn-calc-tab-material",
        "btn-calc-tab-dodelava",
        "btn-calc-tab-povzetek",
        "btn-calc-tab-vse",
    ]:
        click_calc_tab(etikete, tab_id)

    set_input_value(etikete, "#width", "100")
    set_input_value(etikete, "#height", "70")
    set_input_value(etikete, "#quantity", "10000")
    set_input_value(etikete, "#calc-paper-weight", "90")
    set_input_value(etikete, "#calc-paper-price", "1600")
    select_dropdown(etikete, "#calc-paper-unit", "ton")

    select_dropdown(etikete, "#calc-label-grain", "vertical")
    select_dropdown(etikete, "#calc-sheet-grain", "horizontal")
    select_dropdown(etikete, "#calc-sheet-grain", "auto")
    select_dropdown(etikete, "#machine-format", "B2")
    select_dropdown(etikete, "#calc-machine-type-leaves", "S4")
    select_dropdown(etikete, "#calc-color-front-leaves", "4")
    select_dropdown(etikete, "#calc-color-back-leaves", "0")

    base_total = parse_euro(etikete.locator("#res-price-total").inner_text())
    assert base_total > 0
    assert parse_euro(etikete.locator("#res-sheets-leaves-net").inner_text()) > 0

    # Enable lamination and UV finishing
    before_finish = parse_euro(etikete.locator("#res-price-finish").inner_text())
    set_checkbox(etikete, "#f-lam-active", True)
    select_dropdown(etikete, "#f-lam-type", "sijaj")
    set_checkbox(etikete, "#f-uv-active", True)
    select_dropdown(etikete, "#f-uv-type", "sijajni")
    after_finish = parse_euro(etikete.locator("#res-price-finish").inner_text())
    assert after_finish > before_finish


def test_etikete_basket_and_new_item(app_page):
    """ETIKETE: add to basket and click Nova postavka."""
    etikete = switch_main_tab(app_page, "etikete")
    click_calc_tab(etikete, "btn-calc-tab-vse")

    set_input_value(etikete, "#calc-project-name", "Etiketa Vino 100x70")
    set_input_value(etikete, "#width", "100")
    set_input_value(etikete, "#height", "70")
    set_input_value(etikete, "#quantity", "5000")
    set_input_value(etikete, "#calc-paper-weight", "90")
    set_input_value(etikete, "#calc-paper-price", "1500")

    etikete.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(etikete.locator("#basket-items-list")).to_contain_text("Etiketa Vino 100x70")

    app_page.on("dialog", lambda d: d.accept())
    etikete.locator("#btn-new-item-same-quote-inline").click()
    expect(etikete.locator("#calc-project-name")).to_have_value("")
    expect(etikete.locator("#quantity")).to_have_value("")


def test_etikete_basket_preserves_edited_dn_per_item(app_page):
    """ETIKETE: switching basket items preserves each item's edited DN HTML."""
    etikete = switch_main_tab(app_page, "etikete")
    click_calc_tab(etikete, "btn-calc-tab-vse")
    body = etikete.locator("body")

    set_input_value(etikete, "#calc-project-name", "Etiketa A")
    set_input_value(etikete, "#width", "100")
    set_input_value(etikete, "#height", "70")
    set_input_value(etikete, "#quantity", "5000")
    set_input_value(etikete, "#calc-paper-weight", "90")
    set_input_value(etikete, "#calc-paper-price", "1500")
    etikete.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(etikete.locator("#basket-items-list")).to_contain_text("Etiketa A")
    assert body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_ETIKETA_A</div>')") is True

    set_input_value(etikete, "#calc-project-name", "Etiketa B")
    set_input_value(etikete, "#quantity", "10000")
    etikete.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(etikete.locator("#basket-items-list")).to_contain_text("Etiketa B")
    assert body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_ETIKETA_B</div>')") is True

    ids = body.evaluate("""() => {
        const list = JSON.parse(localStorage.getItem('petric_quote_basket') || '[]');
        return {
            a: (list.find(x => x.name === 'Etiketa A') || {}).id,
            b: (list.find(x => x.name === 'Etiketa B') || {}).id
        };
    }""")
    body.evaluate(f"() => loadBasketCalculation({ids['a']!r})")
    assert "DN_ETIKETA_A" in body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_ETIKETA_B" not in body.evaluate("() => g_editedWorkOrderHTML")

    body.evaluate(f"() => loadBasketCalculation({ids['b']!r})")
    assert "DN_ETIKETA_B" in body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_ETIKETA_A" not in body.evaluate("() => g_editedWorkOrderHTML")
