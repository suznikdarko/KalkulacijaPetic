from playwright.sync_api import expect

from helpers import (
    click_calc_tab,
    parse_euro,
    select_dropdown,
    set_checkbox,
    set_input_value,
    switch_main_tab,
)


def test_pola_subtabs_and_basic_calculation(app_page):
    """POLA: switch sub-tabs, fill dimensions/quantity/paper, verify price calculates."""
    pola = switch_main_tab(app_page, "pola")

    for tab_id in [
        "btn-calc-tab-papir-plosce",
        "btn-calc-tab-tisk-stroj",
        "btn-calc-tab-dodelava",
        "btn-calc-tab-povzetek",
        "btn-calc-tab-vse",
    ]:
        click_calc_tab(pola, tab_id)

    select_dropdown(pola, "#calc-prepared-by", "Sašo Slemenšek")
    select_dropdown(pola, "#calc-order-type", "NOVO")
    set_input_value(pola, "#width", "210")
    set_input_value(pola, "#height", "297")
    set_input_value(pola, "#quantity", "2000")
    set_input_value(pola, "#calc-paper-weight", "135")
    set_input_value(pola, "#calc-paper-price", "1200")
    select_dropdown(pola, "#calc-paper-unit", "ton")

    total_1 = parse_euro(pola.locator("#res-price-total").inner_text())
    per_item_1 = parse_euro(pola.locator("#res-price-per-item-stat-final").inner_text())
    assert total_1 > 0
    assert per_item_1 > 0
    assert int(parse_euro(pola.locator("#res-count").inner_text())) >= 1

    # Increasing quantity must increase total price
    set_input_value(pola, "#quantity", "6000")
    total_2 = parse_euro(pola.locator("#res-price-total").inner_text())
    assert total_2 > total_1


def test_pola_dropdowns_shape_machine_colors_and_mutations(app_page):
    """POLA: test shape (rect/round), format, orientation, machine, colors, obrat/SV, mutations."""
    pola = switch_main_tab(app_page, "pola")
    click_calc_tab(pola, "btn-calc-tab-vse")

    set_input_value(pola, "#width", "148")
    set_input_value(pola, "#height", "210")
    set_input_value(pola, "#quantity", "3000")
    set_input_value(pola, "#calc-paper-weight", "150")
    set_input_value(pola, "#calc-paper-price", "1100")

    # Switch to S8 so B2 format is enabled by filterAvailableFormats()
    select_dropdown(pola, "#calc-machine-type", "S8")
    select_dropdown(pola, "#machine-format", "B2")
    select_dropdown(pola, "#item-orientation", "landscape")
    landscape_count = parse_euro(pola.locator("#res-count").inner_text())
    select_dropdown(pola, "#item-orientation", "portrait")
    portrait_count = parse_euro(pola.locator("#res-count").inner_text())
    assert landscape_count >= 1 and portrait_count >= 1
    select_dropdown(pola, "#item-orientation", "auto")

    # Color dropdowns & obrat/SV checkboxes
    select_dropdown(pola, "#calc-color-front", "4")
    select_dropdown(pola, "#calc-color-back", "4")
    price_44 = parse_euro(pola.locator("#res-price-total").inner_text())

    select_dropdown(pola, "#calc-color-back", "0")
    price_40 = parse_euro(pola.locator("#res-price-total").inner_text())
    assert price_44 > price_40

    select_dropdown(pola, "#calc-color-back", "1")
    set_checkbox(pola, "#calc-is-obrat", True)
    price_obrat = parse_euro(pola.locator("#res-price-total").inner_text())
    assert price_obrat > 0
    set_checkbox(pola, "#calc-is-obrat", False)

    # Mutations dropdown: 1-color double-sided mutation with Obrat vs flat & SV
    select_dropdown(pola, "#calc-mut-type", "Mutacija v 1 barvi obojestransko (1/1)")
    set_input_value(pola, "#calc-mut-qty", "2")
    price_mut_flat = parse_euro(pola.locator("#res-price-total").inner_text())
    set_checkbox(pola, "#calc-is-obrat", True)
    price_mut_obrat = parse_euro(pola.locator("#res-price-total").inner_text())
    set_checkbox(pola, "#calc-is-obrat", False)
    set_checkbox(pola, "#calc-is-sv", True)
    price_mut_sv = parse_euro(pola.locator("#res-price-total").inner_text())
    set_checkbox(pola, "#calc-is-sv", False)
    assert price_mut_flat > 0 and price_mut_obrat > 0 and price_mut_sv > 0
    assert price_mut_obrat <= price_mut_flat

    # Switch machine type to digital
    select_dropdown(pola, "#calc-machine-type", "digital")
    price_digital = parse_euro(pola.locator("#res-price-total").inner_text())
    assert price_digital > 0

    # Round shape toggle
    select_dropdown(pola, "#calc-product-shape", "round")
    expect(pola.locator("#round-diameter")).to_be_visible()
    set_input_value(pola, "#round-diameter", "90")
    assert parse_euro(pola.locator("#res-price-total").inner_text()) > 0


def test_pola_finishing_folded_format_margin_and_basket(app_page):
    """POLA: test finishing checkboxes/dropdowns, folded format, margin, email modal, basket."""
    pola = switch_main_tab(app_page, "pola")
    click_calc_tab(pola, "btn-calc-tab-vse")

    set_input_value(pola, "#width", "210")
    set_input_value(pola, "#height", "297")
    set_input_value(pola, "#quantity", "1500")
    set_input_value(pola, "#calc-paper-weight", "170")
    set_input_value(pola, "#calc-paper-price", "1250")

    base_total = parse_euro(pola.locator("#res-price-total").inner_text())
    base_finish = parse_euro(pola.locator("#res-price-finish").inner_text())

    # Enable lamination + select dropdown options
    set_checkbox(pola, "#f-lam-active", True)
    select_dropdown(pola, "#f-lam-type", "soft")
    select_dropdown(pola, "#f-lam-sides", "2")
    after_lam = parse_euro(pola.locator("#res-price-finish").inner_text())
    assert after_lam > base_finish

    # Enable folding + folds dropdown
    set_checkbox(pola, "#f-zgibanje-active", True)
    select_dropdown(pola, "#f-zgibanje-folds", "2")
    after_fold = parse_euro(pola.locator("#res-price-finish").inner_text())
    assert after_fold > after_lam

    # Enable UV varnish + type dropdown
    set_checkbox(pola, "#f-uv-active", True)
    select_dropdown(pola, "#f-uv-type", "sijajni")
    select_dropdown(pola, "#f-uv-sides", "1/0")
    after_uv = parse_euro(pola.locator("#res-price-finish").inner_text())
    assert after_uv >= after_fold

    # Folded format + packaging mode dropdown inside packaging modal
    set_input_value(pola, "#folded-width", "105")
    set_input_value(pola, "#folded-height", "148")
    pola.locator('button[onclick*="openPolaPackagingModal"]').first.click()
    select_dropdown(pola, "#pola-pkg-sel-mode", "natron")
    select_dropdown(pola, "#pola-pkg-sel-mode", "auto")
    pola.locator('button[onclick*="closePolaPackagingModal"]').first.click()

    # Margin adjustment updates total
    before_margin = parse_euro(pola.locator("#res-price-total").inner_text())
    set_input_value(pola, "#calc-margin", "25")
    after_margin = parse_euro(pola.locator("#res-price-total").inner_text())
    assert after_margin > base_total
    assert after_margin != before_margin

    # Open and close Email modal
    pola.locator("#btn-open-email-modal").click()
    expect(pola.locator("#email-modal-overlay")).to_be_visible()
    pola.locator('#email-modal-overlay button[onclick*="closeEmailModal"]').first.click()
    expect(pola.locator("#email-modal-overlay")).to_be_hidden()

    # Basket flow: add item, start new item in same quote, verify fields cleared
    set_input_value(pola, "#calc-project-name", "Letak Test A4")
    pola.locator('.sticky-footer button[onclick*="addToBasket"]').last.click()
    expect(pola.locator("#basket-items-list")).to_contain_text("Letak Test A4")

    # Set item-specific fields that Nova postavka must clear while keeping header fields
    set_input_value(pola, "#calc-customer", "LIVARTIS d.o.o.")
    set_input_value(pola, "#calc-quote-number", "1575/26 II")
    set_input_value(pola, "#calc-margin", "25")
    set_checkbox(pola, "#calc-minus-price", True)
    set_checkbox(pola, "#f-cilinder-zleb", True)
    set_input_value(pola, "#f-uv-extra-waste", "40")
    set_input_value(pola, "#f-zasek-grafotehna-price", "95")
    set_input_value(pola, "#calc-notes", "Opomba prejšnje postavke")
    set_input_value(pola, "#calc-dn-number", "1972/26")
    set_input_value(pola, "#calc-dn-packaging", "v škatle")
    set_checkbox(pola, "#calc-dn-urgent", True)

    app_page.on("dialog", lambda d: d.accept())
    pola.locator("#btn-new-item-same-quote-inline").click()
    expect(pola.locator("#calc-project-name")).to_have_value("")
    expect(pola.locator("#quantity")).to_have_value("")
    expect(pola.locator("#calc-margin")).to_have_value("0")
    expect(pola.locator("#calc-minus-price")).not_to_be_checked()
    expect(pola.locator("#f-cilinder-zleb")).not_to_be_checked()
    expect(pola.locator("#f-uv-extra-waste")).to_have_value("")
    expect(pola.locator("#f-zasek-grafotehna-price")).to_have_value("")
    expect(pola.locator("#calc-notes")).to_have_value("")
    expect(pola.locator("#calc-dn-number")).to_have_value("")
    expect(pola.locator("#calc-dn-packaging")).to_have_value("")
    expect(pola.locator("#calc-dn-urgent")).not_to_be_checked()
    # Quote header stays preserved
    expect(pola.locator("#calc-customer")).to_have_value("LIVARTIS d.o.o.")
    expect(pola.locator("#calc-quote-number")).to_have_value("1575/26 II")
    assert pola.locator("body").evaluate("() => Object.keys(window.g_perQtyMargins || {}).length") == 0
    assert pola.locator("body").evaluate("() => window.g_selectedDnQtyIndex") is None


def test_pola_basket_preserves_edited_dn_per_item(app_page):
    """POLA: switching basket items must save and restore each item's edited DN HTML and header."""
    pola = switch_main_tab(app_page, "pola")
    click_calc_tab(pola, "btn-calc-tab-vse")

    # Add item A
    set_input_value(pola, "#calc-project-name", "Postavka A")
    set_input_value(pola, "#width", "210")
    set_input_value(pola, "#height", "297")
    set_input_value(pola, "#quantity", "500")
    set_input_value(pola, "#calc-paper-weight", "135")
    set_input_value(pola, "#calc-paper-price", "1200")
    pola.locator('.sticky-footer button[onclick*="addToBasket"]').last.click()
    expect(pola.locator("#basket-items-list")).to_contain_text("Postavka A")

    # Save edited DN for item A via the same helper the DN popup calls
    body = pola.locator("body")
    saved_a = body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_HEADER_A_1972</div>')")
    assert saved_a is True

    # Add item B
    set_input_value(pola, "#calc-project-name", "Postavka B")
    set_input_value(pola, "#quantity", "1000")
    pola.locator('.sticky-footer button[onclick*="addToBasket"]').last.click()
    expect(pola.locator("#basket-items-list")).to_contain_text("Postavka B")

    # Save edited DN for item B
    saved_b = body.evaluate("() => window.saveEditedWorkOrderToActiveBasketItem('<div>DN_HEADER_B_1973</div>')")
    assert saved_b is True

    ids = body.evaluate("""() => {
        const list = JSON.parse(localStorage.getItem('petric_quote_basket') || '[]');
        return {
            a: (list.find(x => x.name === 'Postavka A') || {}).id,
            b: (list.find(x => x.name === 'Postavka B') || {}).id
        };
    }""")
    assert ids["a"] is not None and ids["b"] is not None

    # Switch to A -> must restore A's edited DN
    body.evaluate(f"() => loadBasketCalculation({ids['a']!r})")
    dn_a = body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_HEADER_A_1972" in dn_a
    assert "DN_HEADER_B_1973" not in dn_a

    # Switch back to B -> must restore B's edited DN
    body.evaluate(f"() => loadBasketCalculation({ids['b']!r})")
    dn_b = body.evaluate("() => g_editedWorkOrderHTML")
    assert "DN_HEADER_B_1973" in dn_b
    assert "DN_HEADER_A_1972" not in dn_b

    # Verify both are persisted in localStorage
    stored = body.evaluate("""() => {
        const list = JSON.parse(localStorage.getItem('petric_quote_basket') || '[]');
        return {
            a: ((list.find(x => x.name === 'Postavka A') || {}).snapshot || {}).editedWorkOrderHTML || '',
            b: ((list.find(x => x.name === 'Postavka B') || {}).snapshot || {}).editedWorkOrderHTML || ''
        };
    }""")
    assert "DN_HEADER_A_1972" in stored["a"]
    assert "DN_HEADER_B_1973" in stored["b"]


def test_pola_per_quantity_margins(app_page):
    """POLA: multiple quantities reveal per-qty margin inputs and apply each margin separately."""
    pola = switch_main_tab(app_page, "pola")
    click_calc_tab(pola, "btn-calc-tab-vse")

    set_input_value(pola, "#width", "210")
    set_input_value(pola, "#height", "297")
    set_input_value(pola, "#quantity", "500, 1000")
    set_input_value(pola, "#calc-paper-weight", "135")
    set_input_value(pola, "#calc-paper-price", "1200")
    set_input_value(pola, "#calc-margin", "0")

    body = pola.locator("body")
    body.evaluate("() => window.renderPerQtyMarginInputs(true)")
    expect(pola.locator("#per-qty-margin-container")).to_be_visible()
    inputs = pola.locator("#per-qty-margin-container .per-qty-margin-input")
    expect(inputs).to_have_count(2)

    base_0 = body.evaluate("() => calculateForSingleQty(500, undefined, undefined, undefined, 500, 0).totalPrice")
    base_1 = body.evaluate("() => calculateForSingleQty(1000, undefined, undefined, undefined, 1000, 1).totalPrice")

    inputs.nth(0).fill("10")
    inputs.nth(0).dispatch_event("change")
    inputs.nth(1).fill("30")
    inputs.nth(1).dispatch_event("change")

    assert body.evaluate("() => window.getEffectiveMargin(0)") == 10
    assert body.evaluate("() => window.getEffectiveMargin(1)") == 30

    m_0 = body.evaluate("() => calculateForSingleQty(500, undefined, undefined, undefined, 500, 0).totalPrice")
    m_1 = body.evaluate("() => calculateForSingleQty(1000, undefined, undefined, undefined, 1000, 1).totalPrice")
    assert m_0 > base_0
    assert m_1 > base_1
    assert (m_1 / base_1) > (m_0 / base_0)

    # Single quantity hides per-qty container again
    set_input_value(pola, "#quantity", "500")
    body.evaluate("() => window.renderPerQtyMarginInputs(true)")
    expect(pola.locator("#per-qty-margin-container")).to_be_hidden()

