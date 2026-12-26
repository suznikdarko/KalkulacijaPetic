from playwright.sync_api import expect

from helpers import parse_euro, select_dropdown, set_input_value, switch_main_tab


def test_krka_format_dropdown_colors_and_pricing(app_page):
    """KRKA: select format from cenik dropdown, change quantity/colors/varnish/bands, verify price & work order."""
    krka = switch_main_tab(app_page, "krka")

    # Dynamically populated format dropdown should have options beyond placeholder
    format_sel = krka.locator("#krka-format-select")
    options = format_sel.locator("option").all()
    assert len(options) > 2

    # Select first real preset format (not empty placeholder or 'custom')
    chosen_val = None
    for opt in options:
        val = opt.get_attribute("value") or ""
        if val and val != "custom":
            chosen_val = val
            break
    assert chosen_val is not None
    format_sel.select_option(chosen_val)
    format_sel.dispatch_event("change")

    expect(krka.locator("#krka-dim-o")).not_to_have_value("")
    expect(krka.locator("#krka-dim-z")).not_to_have_value("")

    set_input_value(krka, "#krka-quantity", "10000")
    select_dropdown(krka, "#calc-order-type", "Ponatis")
    select_dropdown(krka, "#krka-colors-front", "4")
    select_dropdown(krka, "#krka-colors-back", "1")
    select_dropdown(krka, "#krka-varnish-select", "1/0")
    select_dropdown(krka, "#krka-band-size", "100")

    total_10k = parse_euro(krka.locator("#krka-price-total").input_value())
    unit_10k = parse_euro(krka.locator("#krka-price-unit").input_value())
    assert total_10k > 0
    assert unit_10k > 0
    assert int(parse_euro(krka.locator("#krka-bands-count").input_value())) == 100

    # Changing quantity updates total price and bands count
    set_input_value(krka, "#krka-quantity", "20000")
    total_20k = parse_euro(krka.locator("#krka-price-total").input_value())
    assert total_20k > total_10k
    assert int(parse_euro(krka.locator("#krka-bands-count").input_value())) == 200

    # Work order sheet preview updates with quantity
    expect(krka.locator("#krka-work-order-sheet")).to_contain_text("KRKA")


def test_krka_email_modal_and_reset(app_page):
    """KRKA: open/close email modal and click Ponastavi."""
    krka = switch_main_tab(app_page, "krka")

    krka.locator("#btn-open-email-modal").click()
    expect(krka.locator("#email-modal-overlay")).to_be_visible()
    krka.locator('#email-modal-overlay button[onclick*="closeEmailModal"]').first.click()
    expect(krka.locator("#email-modal-overlay")).to_be_hidden()

    krka.locator('button[onclick*="resetWorkOrderToDefault"]').click()
    expect(krka.locator("#krka-work-order-sheet")).to_be_visible()
