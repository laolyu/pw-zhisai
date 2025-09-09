def test_demo(page):
    page.goto("https://playwright.dev")
    assert page.inner_text('h1') == 'Playwright'