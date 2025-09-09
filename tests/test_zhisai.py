r"""
Playwright  attach 已登录浏览器示例
---------------------------------
1. 提前启动浏览器（一次即可）：
   "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" ^
     --remote-debugging-port=9222 ^
     --user-data-dir=%USERPROFILE%\AppData\Local\Edge\PwProfile
2. 手动登录一次，保持浏览器开着。
3. 运行：pytest test_attach.py -s
"""
from time import sleep
from playwright.sync_api import sync_playwright
import pytest

@pytest.fixture(scope="session")
def page():
    with sync_playwright() as p:
        # 连接到本地调试端口
        browser = p.chromium.connect_over_cdp("http://localhost:9222")
        # 复用第一个已开标签页（登录后的）
        page = browser.contexts[0].pages[0]
        yield page
        # 测试结束不关闭浏览器，仅断开连接
        browser.close()

from playwright.sync_api import Page, expect

def test_flow(page: Page):
    # 1. 打开入口
    # page.goto(r"https://www.zhisai.net/tournaments/e895347935df691675493?tournamentName=2025年全国国际象棋%20棋协大师赛（盘锦站）")  # ← 换成实际地址
    page.wait_for_load_state("domcontentloaded")

    # 2. 一键报名 → 确定 → 同意
    enroll_btn = page.get_by_text("一键报名", exact=True)
    enroll_btn.scroll_into_view_if_needed()
    enroll_btn.click()

    confirm_btn = page.locator("#modalDialog").get_by_text("确定", exact=True)
    confirm_btn.wait_for(state="visible")
    confirm_btn.scroll_into_view_if_needed()
    confirm_btn.click()

    # 使用更精确的 div 按钮定位，避免点到外层链接
    agree_btn = page.locator(
        "div.btn.btn-sm.btn-primary.inline.center",
        has_text="同意"
    ).first
    agree_btn.wait_for(state="visible")
    agree_btn.scroll_into_view_if_needed()
    # 点击“同意”（不等待导航，后续等待具体元素）
    agree_btn.click()


    # # 3. 后续 6 次点击（含下拉三角）
    # page.locator("xpath=//div[@id='app']/div/div/div/div[2]/div/div/div/div[6]/div/div[3]").click()
    # page.locator("xpath=//div[@id='modalDialog']/div[3]/div").click()

    # 打开下拉：点击包含“请选择”的真实触发器
    trigger = page.locator("div.pasm.pointer.box", has_text="请选择").first
    trigger.wait_for(state="visible")
    trigger.scroll_into_view_if_needed()
    trigger.click()

    # 直接按文本前缀匹配（忽略括号内动态内容），等待并点击该选项
    target_option = page.locator(
        "xpath=//*/text()[contains(normalize-space(.), '男子一级棋士组')]/parent::*"
    ).first
    target_option.wait_for(state="visible", timeout=10000)
    target_option.scroll_into_view_if_needed()
    target_option.hover()
    target_option.click(force=True)

    # 断言触发器文本包含固定前缀，确认选中
    expect(page.locator("div.pasm.pointer.box")).to_contain_text("男子一级棋士组")

    page.locator("[name='applybaomingForm.trainer']").click()

    # 4. 填写文本
    page.locator("[name='applybaomingForm.trainer']").fill("常明浩")
    page.locator("[name='applybaomingForm.teamLeaderPhone']").fill("13761573370")

    # 5. 继续两个按钮
    page.locator("xpath=//div[@id='app']/div/div/div[2]/form/div/div/div[7]/div[2]/div/div/div/div/img").click()
    # sleep(10)
    page.locator("xpath=//div[@id='app']/div/div/div[2]/form/div[2]/div[2]/div[2]/button").click()

    # 6. 软断言
    expect(page.locator("text=提交成功")).to_be_visible()