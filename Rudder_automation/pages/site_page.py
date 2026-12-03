from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError


class SitePage:

    def __init__(self, page: Page):

        self.page = page

        # ============================================================
        # CONFIGURATION
        # ============================================================

        self.site_name = "chaitanya@zengroup.co.in"

        # ============================================================
        # CLOUD SITE MENU
        # ============================================================

        self.cloud_site_menu = page.locator(
            "#LICloudSite > a"
        )

        # ============================================================
        # SITE TABLE
        # ============================================================

        self.site_table = page.locator(
            "#ajax_list_sites"
        )

        # ============================================================
        # SWITCH MENU
        # ============================================================

        self.switch_menu = page.locator(
            "#LISWITCH > a"
        )

        # ============================================================
        # SWITCH LIST
        # ============================================================

        self.switch_list_menu = page.locator(
            "#LISWITCH_List > a"
        )

        # ============================================================
        # SWITCH LIST RESULT
        # ============================================================

        self.switch_list_result = page.locator(
            "#Result_222"
        )

    # ==================================================================
    # OPEN CLOUD SITE MENU
    # ==================================================================

    def open_site_menu(self):

        print("=" * 80)
        print("OPENING CLOUD SITE MENU")
        print("=" * 80)

        # --------------------------------------------------------------
        # Wait for Cloud Site menu
        # --------------------------------------------------------------

        self.page.locator(
            "#LICloudSite"
        ).wait_for(
            state="visible",
            timeout=15000
        )

        # --------------------------------------------------------------
        # Actual clickable <a>
        #
        # <li id="LICloudSite">
        #     <a ...>
        #         <i ...>
        #     </a>
        # </li>
        # --------------------------------------------------------------

        cloud_site_link = self.page.locator(
            "#LICloudSite > a"
        )

        cloud_site_link.wait_for(
            state="visible",
            timeout=15000
        )

        print("Cloud Site menu found.")

        cloud_site_link.scroll_into_view_if_needed()

        cloud_site_link.click()

        print("Cloud Site menu clicked.")

        # --------------------------------------------------------------
        # Wait for Site List table
        # --------------------------------------------------------------

        try:

            self.site_table.wait_for(
                state="visible",
                timeout=15000
            )

            print(
                "Site List table opened successfully."
            )

        except PlaywrightTimeoutError:

            print(
                "Site table not visible immediately."
            )

            self.page.wait_for_timeout(2000)

        self.page.wait_for_timeout(1000)

    # ==================================================================
    # SELECT SITE
    # ==================================================================

    def select_site(self, max_pages=100):

        print("=" * 80)
        print("SELECTING SITE")
        print("=" * 80)

        print(
            f"Target site: {self.site_name}"
        )

        # ============================================================== 
        # MAKE SURE SITE TABLE EXISTS
        # ==============================================================

        if self.site_table.count() == 0:

            raise Exception(
                "Site table '#ajax_list_sites' "
                "was not found."
            )

        # ============================================================== 
        # SEARCH PAGE BY PAGE
        # ==============================================================

        for page_number in range(1, max_pages + 1):

            print("")
            print("=" * 80)
            print(
                f"SEARCHING SITE LIST - PAGE {page_number}"
            )
            print("=" * 80)

            # ----------------------------------------------------------
            # Wait for table
            # ----------------------------------------------------------

            self.site_table.wait_for(
                state="visible",
                timeout=30000
            )

            # ----------------------------------------------------------
            # Wait for at least one row
            # ----------------------------------------------------------

            rows = self.page.locator(
                "#ajax_list_sites tbody tr"
            )

            try:

                rows.first.wait_for(
                    state="visible",
                    timeout=15000
                )

            except PlaywrightTimeoutError:

                print(
                    "Site rows are not visible yet."
                )

                self.page.wait_for_timeout(2000)

            # ==========================================================
            # SEARCH TARGET SITE
            # ==========================================================

            site_links = self.page.locator(
                "#ajax_list_sites tbody tr td a"
            )

            site_count = site_links.count()

            print(
                f"Visible site links: {site_count}"
            )

            found = False

            for i in range(site_count):

                current_site = site_links.nth(i)

                try:

                    site_text = (
                        current_site.inner_text()
                        .strip()
                    )

                except Exception:

                    continue

                print(
                    f"Site {i + 1}: {site_text}"
                )

                if site_text == self.site_name:

                    found = True

                    print("")
                    print("*" * 80)
                    print(
                        f"SITE FOUND ON PAGE "
                        f"{page_number}"
                    )
                    print(
                        f"Site: {self.site_name}"
                    )
                    print("*" * 80)

                    # --------------------------------------------------
                    # Scroll
                    # --------------------------------------------------

                    current_site.scroll_into_view_if_needed()

                    self.page.wait_for_timeout(300)

                    # --------------------------------------------------
                    # Click site
                    # --------------------------------------------------

                    print("Clicking site...")

                    current_site.click()

                    print(
                        "Site clicked successfully."
                    )

                    # --------------------------------------------------
                    # Wait for navigation
                    # --------------------------------------------------

                    try:

                        self.page.wait_for_load_state(
                            "domcontentloaded",
                            timeout=30000
                        )

                    except PlaywrightTimeoutError:

                        pass

                    self.page.wait_for_timeout(1000)

                    print(
                        f"Site Dashboard URL: "
                        f"{self.page.url}"
                    )

                    return

            # ==========================================================
            # SITE NOT FOUND ON CURRENT PAGE
            # ==========================================================

            if not found:

                print(
                    f"Site '{self.site_name}' "
                    f"not found on page "
                    f"{page_number}."
                )

            # ==========================================================
            # NEXT BUTTON
            # ==========================================================

            next_container = self.page.locator(
                "#ajax_list_sites_next"
            )

            next_button = self.page.locator(
                "#ajax_list_sites_next > a"
            )

            # ----------------------------------------------------------
            # Fallback selector
            # ----------------------------------------------------------

            if next_button.count() == 0:

                print(
                    "Primary Next selector "
                    "not found."
                )

                next_button = self.page.locator(
                    "li.paginate_button.next a"
                )

            # ----------------------------------------------------------
            # Next not found
            # ----------------------------------------------------------

            if next_button.count() == 0:

                raise Exception(
                    f"Next button not found. "
                    f"Site '{self.site_name}' "
                    f"could not be located."
                )

            # ==========================================================
            # CHECK DISABLED
            # ==========================================================

            if next_container.count() > 0:

                next_class = (
                    next_container.first
                    .get_attribute("class")
                    or ""
                )

            else:

                parent_li = next_button.first.locator("..")

                next_class = (
                    parent_li.get_attribute("class")
                    or ""
                )

            print(
                f"Next button class: "
                f"{next_class}"
            )

            # ----------------------------------------------------------
            # LAST PAGE
            # ----------------------------------------------------------

            if "disabled" in next_class.lower():

                raise Exception(
                    f"Site '{self.site_name}' "
                    f"not found after checking "
                    f"{page_number} page(s)."
                )

            # ==========================================================
            # SAVE CURRENT FIRST ROW TEXT
            # ==========================================================

            first_row = self.page.locator(
                "#ajax_list_sites tbody tr"
            ).first

            old_first_row_text = ""

            try:

                old_first_row_text = (
                    first_row.inner_text()
                    .strip()
                )

            except Exception:

                pass

            # ==========================================================
            # CLICK NEXT
            # ==========================================================

            print(
                f"Clicking Next: "
                f"{page_number} -> "
                f"{page_number + 1}"
            )

            next_button.first.scroll_into_view_if_needed()

            next_button.first.click()

            # ==========================================================
            # WAIT FOR DATATABLES REDRAW
            #
            # IMPORTANT:
            # Do NOT use wait_for_function().
            #
            # Instead wait until the first row text changes.
            # ==========================================================

            try:

                if old_first_row_text:

                    self.page.wait_for_timeout(300)

                    for _ in range(20):

                        try:

                            new_first_row_text = (
                                self.page.locator(
                                    "#ajax_list_sites tbody tr"
                                )
                                .first
                                .inner_text()
                                .strip()
                            )

                            if (
                                new_first_row_text
                                != old_first_row_text
                            ):

                                break

                        except Exception:

                            pass

                        self.page.wait_for_timeout(
                            500
                        )

                else:

                    self.page.wait_for_timeout(
                        1000
                    )

            except Exception:

                print(
                    "DataTables redraw wait "
                    "failed."
                )

                self.page.wait_for_timeout(
                    1000
                )

            print(
                f"Page {page_number + 1} "
                f"loaded."
            )

        # ============================================================== 
        # SITE NOT FOUND
        # ==============================================================

        raise Exception(
            f"Site '{self.site_name}' "
            f"could not be found within "
            f"{max_pages} pages."
        )

    # ==================================================================
    # OPEN SWITCH MENU
    # ==================================================================

    def open_switch_menu(self):

        print("=" * 80)
        print("OPENING SWITCH MENU")
        print("=" * 80)

        self.switch_menu.wait_for(
            state="visible",
            timeout=15000
        )

        self.switch_menu.click()

        print(
            "Switch menu opened successfully."
        )

        self.page.wait_for_timeout(1000)

    # ==================================================================
    # OPEN SWITCH LIST
    # ==================================================================

    def open_switch_list(self):

        print("=" * 80)
        print("OPENING SWITCH LIST")
        print("=" * 80)

        self.switch_list_menu.wait_for(
            state="visible",
            timeout=15000
        )

        self.switch_list_menu.click()

        print(
            "Switch List clicked successfully."
        )

        self.wait_for_switch_list()

    # ==================================================================
    # WAIT FOR SWITCH LIST
    # ==================================================================

    def wait_for_switch_list(self):

        print("=" * 80)
        print("WAITING FOR SWITCH LIST")
        print("=" * 80)

        self.switch_list_result.wait_for(
            state="visible",
            timeout=30000
        )

        self.page.wait_for_timeout(5000)

        print(
            "Switch List loaded successfully."
        )

        print(
            f"Switch List URL: "
            f"{self.page.url}"
        )

    # ==================================================================
    # CLICK SWITCH BY SERIAL NUMBER
    # ==================================================================

    def click_switch_by_serial_number(
        self,
        serial_number
    ):

        print("=" * 80)
        print(
            f"OPENING SWITCH: "
            f"{serial_number}"
        )
        print("=" * 80)

        # ============================================================== 
        # EXACT IMAGE XPATH
        # ==============================================================

        switch_image_xpath = (
            f"//*[@id='imagOnOffId_{serial_number}']"
        )

        print(
            f"Switch image XPath:\n"
            f"{switch_image_xpath}"
        )

        switch_image = self.page.locator(
            switch_image_xpath
        )

        # ============================================================== 
        # WAIT FOR IMAGE
        # ==============================================================

        try:

            switch_image.wait_for(
                state="visible",
                timeout=15000
            )

        except PlaywrightTimeoutError:

            raise Exception(
                f"Switch image not found.\n"
                f"Serial number: "
                f"{serial_number}\n"
                f"XPath: "
                f"{switch_image_xpath}"
            )

        print(
            "Switch image found."
        )

        # ============================================================== 
        # SCROLL
        # ==============================================================

        switch_image.scroll_into_view_if_needed()

        old_url = self.page.url

        # ============================================================== 
        # TRY IMAGE CLICK
        # ==============================================================

        print(
            "Trying exact image click..."
        )

        switch_image.click()

        self.page.wait_for_timeout(1500)

        try:

            self.page.wait_for_load_state(
                "domcontentloaded",
                timeout=10000
            )

        except PlaywrightTimeoutError:

            pass

        new_url = self.page.url

        # ============================================================== 
        # SUCCESS
        # ==============================================================

        if new_url != old_url:

            print(
                f"Switch {serial_number} "
                f"opened successfully."
            )

            print(
                f"Switch URL: {new_url}"
            )

            return

        # ============================================================== 
        # FALLBACK - PARENT <a>
        # ==============================================================

        print(
            "Image click did not navigate."
        )

        print(
            "Trying parent <a>..."
        )

        switch_link = self.page.locator(
            f"//*[@id='imagOnOffId_{serial_number}']"
            f"/parent::a"
        )

        switch_link.wait_for(
            state="visible",
            timeout=10000
        )

        switch_link.click()

        self.page.wait_for_timeout(1500)

        try:

            self.page.wait_for_load_state(
                "domcontentloaded",
                timeout=30000
            )

        except PlaywrightTimeoutError:

            pass

        final_url = self.page.url

        if final_url == old_url:

            raise Exception(
                f"Switch '{serial_number}' "
                f"could not be opened."
            )

        print(
            f"Switch {serial_number} "
            f"opened successfully."
        )

        print(
            f"Switch URL: {final_url}"
        )

    # ==================================================================
    # COMPLETE SITE -> SWITCH LIST FLOW
    # ==================================================================

    def open_switch_list_from_site(self):

        print("=" * 80)
        print(
            "OPENING SWITCH LIST FROM SITE"
        )
        print("=" * 80)

        # --------------------------------------------------------------
        # 1. Open Cloud Site
        # --------------------------------------------------------------

        self.open_site_menu()

        # --------------------------------------------------------------
        # 2. Select Site
        # --------------------------------------------------------------

        self.select_site()

        # --------------------------------------------------------------
        # 3. Open Switch Menu
        # --------------------------------------------------------------

        self.open_switch_menu()

        # --------------------------------------------------------------
        # 4. Open Switch List
        # --------------------------------------------------------------

        self.open_switch_list()

        print("=" * 80)
        print(
            "SWITCH LIST OPENED SUCCESSFULLY"
        )
        print("=" * 80)