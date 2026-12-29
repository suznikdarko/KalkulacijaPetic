from playwright.sync_api import expect

from helpers import (
    click_calc_tab,
    parse_euro,
    select_dropdown,
    set_checkbox,
    set_input_value,
    switch_main_tab,
)


def test_kuverte_preset_dropdown_updates_dimensions_and_price(app_page):
    """KUVERTE: select envelope presets, verify width/height update, change machine/colors/margin."""
    kuverte = switch_main_tab(app_page, "kuverte")

    for tab_id in [
        "btn-calc-tab-osnovni",
        "btn-calc-tab-tisk-dodelava",
        "btn-calc-tab-cene",
        "btn-calc-tab-vse",
    ]:
        click_calc_tab(kuverte, tab_id)

    select_dropdown(kuverte, "#envelope-preset", "C5_LO")
    expect(kuverte.locator("#width")).to_have_value("229")
    expect(kuverte.locator("#height")).to_have_value("162")

    select_dropdown(kuverte, "#envelope-preset", "C4_BO")
    expect(kuverte.locator("#width")).to_have_value("324")
    expect(kuverte.locator("#height")).to_have_value("229")

    select_dropdown(kuverte, "#envelope-preset", "Amerikanka_LO")
    expect(kuverte.locator("#width")).to_have_value("230")
    expect(kuverte.locator("#height")).to_have_value("110")

    set_input_value(kuverte, "#calc-quantities", "1000")
    set_input_value(kuverte, "#calc-material-price", "35")
    select_dropdown(kuverte, "#calc-machine", "S4")
    select_dropdown(kuverte, "#calc-colors-front", "2")
    select_dropdown(kuverte, "#calc-colors-back", "0")

    total_20 = parse_euro(kuverte.locator("#sticky-price-total-bottom").inner_text())
    assert total_20 > 0

    # Increasing colors and margin increases total price
    select_dropdown(kuverte, "#calc-colors-front", "4")
    total_40 = parse_euro(kuverte.locator("#sticky-price-total-bottom").inner_text())
    assert total_40 > total_20

    set_checkbox(kuverte, "#calc-is-obrat", True)
    set_input_value(kuverte, "#calc-margin", "30")
    total_margin = parse_euro(kuverte.locator("#sticky-price-total-bottom").inner_text())
    assert total_margin > 0


def test_kuverte_basket_and_clear(app_page):
    """KUVERTE: add to basket and clear basket."""
    kuverte = switch_main_tab(app_page, "kuverte")
    click_calc_tab(kuverte, "btn-calc-tab-vse")

    set_input_value(kuverte, "#calc-project-name", "Kuverte C5 Test")
    select_dropdown(kuverte, "#envelope-preset", "C5_LO")
    set_input_value(kuverte, "#calc-quantities", "2000")
    set_input_value(kuverte, "#calc-material-price", "30")

    kuverte.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(kuverte.locator("#basket-items-list")).to_contain_text("Kuverte C5 Test")

    app_page.on("dialog", lambda d: d.accept())
    kuverte.locator('button[onclick*="clearBasket"]:visible').first.click()
    expect(kuverte.locator("#basket-container")).to_be_hidden()


def test_kuverte_basket_preserves_edited_dn_per_item(app_page):
    """KUVERTE: switching basket items preserves each item's edited DN HTML."""
    kuverte = switch_main_tab(app_page, "kuverte")
    click_calc_tab(kuverte, "btn-calc-tab-vse")
    body = kuverte.locator("body")

    set_input_value(kuverte, "#calc-project-name", "Kuverta A")
    select_dropdown(kuverte, "#envelope-preset", "C5_LO")
    set_input_value(kuverte, "#calc-quantities", "2000")
    set_input_value(kuverte, "#calc-material-price", "30")
    kuverte.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(kuverte.locator("#basket-items-list")).to_contain_text("Kuverta A")
    assert body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_KUVERTA_A</div>')") is True

    set_input_value(kuverte, "#calc-project-name", "Kuverta B")
    set_input_value(kuverte, "#calc-quantities", "4000")
    kuverte.locator('button[onclick*="addToBasket"]:visible').first.click()
    expect(kuverte.locator("#basket-items-list")).to_contain_text("Kuverta B")
    assert body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_KUVERTA_B</div>')") is True

    ids = body.evaluate("""() => {
        const list = JSON.parse(localStorage.getItem('petric_quote_basket') || '[]');
        return {
            a: (list.find(x => x.name === 'Kuverta A') || {}).id,
            b: (list.find(x => x.name === 'Kuverta B') || {}).id
        };
    }""")
    body.evaluate(f"() => loadBasketCalculation({ids['a']!r})")
    assert "DN_KUVERTA_A" in body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_KUVERTA_B" not in body.evaluate("() => g_editedWorkOrderHTML")

    body.evaluate(f"() => loadBasketCalculation({ids['b']!r})")
    assert "DN_KUVERTA_B" in body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_KUVERTA_A" not in body.evaluate("() => g_editedWorkOrderHTML")
