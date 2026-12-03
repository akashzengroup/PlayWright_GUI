from playwright.sync_api import Page


class DevicePage:

    def __init__(self, page: Page):

        self.page = page

        self.device_menu = page.locator(
            'xpath=//*[@id="LICloudDevices"]/a'
        )

    def open(self):

        print("\n" + "=" * 80)
        print("OPENING DEVICE PAGE")
        print("=" * 80)

        self.device_menu.click()

        try:
            self.page.wait_for_load_state(
                "networkidle"
            )
        except Exception:
            pass

        # Allow page-load APIs/WebSocket messages
        self.page.wait_for_timeout(5000)

        print(
            "Device page opened successfully."
        )