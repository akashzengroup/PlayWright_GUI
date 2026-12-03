from playwright.sync_api import Page


class LoginPage:

    def __init__(self, page: Page):

        self.page = page

        # Username
        self.username = page.locator(
            '//*[@id="email"]'
        )

        # Next button
        self.next_button = page.locator(
            '//*[@id="user_check"]'
        )

        # Password
        self.password = page.locator(
            '//*[@id="password"]'
        )

        # Login button
        self.login_button = page.locator(
            '//*[@id="passwrd_step"]'
        )

    def open(self, url):

        self.page.goto(url)

        self.page.wait_for_timeout(5000)

    def login(self, username, password):

        print("\nEntering username...")

        self.username.fill(username)

        self.page.wait_for_timeout(5000)

        print("Clicking Next...")

        self.next_button.click()

        self.page.wait_for_timeout(5000)

        print("Entering password...")

        self.password.fill(password)

        self.page.wait_for_timeout(5000)

        print("Clicking Login...")

        self.login_button.click()

        self.page.wait_for_timeout(5000)

        print("Login completed.")