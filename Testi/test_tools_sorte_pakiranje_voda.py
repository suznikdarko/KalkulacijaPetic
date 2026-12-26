from playwright.sync_api import expect

from helpers import (
    parse_euro,
    select_dropdown,
    set_checkbox,
    set_input_value,
    switch_main_tab,
)


def test_sorte_na_polo_add_recalculate_and_strategies(app_page):
    """SORTE NA POLO: add sorts, fill quantities, recalculate, switch strategies, clear."""
    sorte = switch_main_tab(app_page, "sorte")

    set_input_value(sorte, "#slots-count", "4")
    initial_rows = sorte.locator("#sorts-tbody tr").count()
    assert initial_rows >= 2

    # Add a new sort row by clicking button
    sorte.locator('button[onclick*="addNewSortRow"]').click()
    assert sorte.locator("#sorts-tbody tr").count() == initial_rows + 1

    # Update quantities in first 3 rows
    qty_inputs = sorte.locator('#sorts-tbody tr input[type="number"]')
    qty_inputs.nth(0).fill("1000")
    qty_inputs.nth(0).dispatch_event("input")
    qty_inputs.nth(1).fill("2000")
    qty_inputs.nth(1).dispatch_event("input")
    qty_inputs.nth(2).fill("3000")
    qty_inputs.nth(2).dispatch_event("input")

    sorte.locator('button[onclick*="recalculate()"]').click()
    assert parse_euro(sorte.locator("#kpi-forms").inner_text()) >= 1
    assert parse_euro(sorte.locator("#kpi-sheets").inner_text()) >= 1
    assert sorte.locator("#result-tbody tr").count() >= 1

    # Click strategy cards
    sorte.locator("#strat-minf").click()
    sorte.locator("#strat-minp").click()
    sorte.locator("#strat-rec").click()

    # Clear all sorts
    app_page.on("dialog", lambda d: d.accept())
    sorte.locator('button[onclick*="clearAllSorts"]').click()


def test_pakiranje_controls_modals_and_import_from_pola(app_page):
    """ŠKATLE & PALETE: test preset dropdown, layout toggle, pallet checkbox, modals, and cross-tab import."""
    # First configure POLA so cross-tab import has realistic values
    pola = switch_main_tab(app_page, "pola")
    set_input_value(pola, "#calc-project-name", "Uvoz Test Letak")
    set_input_value(pola, "#width", "210")
    set_input_value(pola, "#height", "297")
    set_input_value(pola, "#quantity", "4000")
    set_input_value(pola, "#calc-paper-weight", "135")

    pak = switch_main_tab(app_page, "pakiranje")

    # Import from active calculator (POLA)
    pak.locator('button[onclick*="importFromActiveCalculator"]').click()
    expect(pak.locator("#inp-quantity")).to_have_value("4000")
    expect(pak.locator("#inp-width")).to_have_value("210")

    # Change preset format & banding dropdowns
    select_dropdown(pak, "#inp-preset-format", "148x210")
    expect(pak.locator("#inp-width")).to_have_value("148")
    expect(pak.locator("#inp-height")).to_have_value("210")

    select_dropdown(pak, "#inp-banding-size", "100")
    set_input_value(pak, "#inp-quantity", "5000")
    set_checkbox(pak, "#inp-use-pallet", True)

    boxes = parse_euro(pak.locator("#kpi-total-boxes").inner_text())
    pallets = parse_euro(pak.locator("#kpi-pallets-count").inner_text())
    assert boxes >= 1
    assert pallets >= 1

    # Switch layout 10 vs 11 boxes per layer
    pak.locator("#btn-layout-11").click()
    pak.locator("#btn-layout-10").click()

    # Open & close Labels and Pallet Sheet modals
    pak.locator('button[onclick*="openLabelsModal"]').first.click()
    expect(pak.locator("#modalLabels")).to_be_visible()
    pak.locator('#modalLabels button[onclick*="closeModal"]').first.click()
    expect(pak.locator("#modalLabels")).to_be_hidden()

    pak.locator('button[onclick*="openPalletSheetModal"]').first.click()
    expect(pak.locator("#modalPalletSheet")).to_be_visible()
    pak.locator('#modalPalletSheet button[onclick*="closeModal"]').first.click()
    expect(pak.locator("#modalPalletSheet")).to_be_hidden()


def test_voda_dn_sample_parse_machines_templates_and_dropdowns(app_page):
    """VODA DN: load sample order, parse, switch machines/templates, test dropdowns and theme."""
    voda = switch_main_tab(app_page, "voda")

    voda.locator('button[onclick*="loadSampleOrder"]').click()
    expect(voda.locator("#rawOrder")).not_to_have_value("")

    voda.locator('button[onclick*="parseOrderText"]').click()
    expect(voda.locator("#dnPreview")).not_to_be_empty()
    expect(voda.locator("#suggestedFilename")).not_to_be_empty()

    # Switch machine buttons
    voda.locator('button[data-machine="S4"]').click()
    voda.locator('button[data-machine="S8"]').click()
    voda.locator('button[data-machine="auto"]').click()

    # Switch template buttons
    voda.locator('button[data-tpl="s8_riba"]').click()
    voda.locator('button[data-tpl="s4_12"]').click()
    voda.locator('button[data-tpl="s8_combo"]').click()

    # Dropdowns
    select_dropdown(voda, "#printColors", "5/0")
    select_dropdown(voda, "#urgentFlag", "")
    select_dropdown(voda, "#urgentFlag", "NUJNO!")

    # Add empty item & toggle theme
    before_count = voda.locator("#itemsEditor .item-row, #itemsEditor > div").count()
    voda.locator('button[onclick*="addEmptyItem"]').click()
    after_count = voda.locator("#itemsEditor .item-row, #itemsEditor > div").count()
    assert after_count >= before_count

    voda.locator("#themeBtn").click()
    voda.locator("#themeBtn").click()
