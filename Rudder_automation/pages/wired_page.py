from playwright.sync_api import Page


class WiredPage:

    def __init__(self, page: Page):

        self.page = page

        # Wired menu
        self.wired_menu = page.locator(
            'xpath=//*[@id="LINetworkWideWired"]/a'
        )

        # Backup & Restore submenu
        self.backup_restore_menu = page.locator(
            'xpath=//*[@id="LISWITCH_OrgBackupRestore"]/a'
        )

        # Bulk Port Configuration menu
        self.bulk_port_configuration_menu = page.locator(
            'xpath=//*[@id="LISWITCHBulkPortConfigration"]/a'
        )

        # Backup & Restore page controls
        self.file_input = page.locator(
            'xpath=//*[@id="brLocalFile"]'
        )

        self.device_checkbox = page.locator(
            'xpath=//*[@id="MultipleDevice_4"]'
        )

        self.save_button = page.locator(
            'xpath=//*[@id="saveData"]'
        )

        # Restore confirmation button
        self.restore_button = page.locator(
            'xpath=/html/body/div[3]/div/div[4]/div[2]/button'
        )

        # Bulk Port Configuration switch selection checkboxes
        # Do NOT use MultiplePort_1, MultiplePort_24 etc.
        # because port numbering starts again for every switch.
        self.bulk_switch_checkboxes = page.locator(
            'input[name="MultiplePort[]"]'
        )

    def open_wired_menu(self):

        print("\n" + "=" * 80)
        print("OPENING WIRED MENU")
        print("=" * 80)

        self.wired_menu.click()

        try:
            self.page.wait_for_load_state("networkidle")
        except Exception:
            pass

        print("Wired menu opened successfully.")

    def open_backup_restore(self):

        print("\n" + "=" * 80)
        print("OPENING BACKUP & RESTORE")
        print("=" * 80)

        self.backup_restore_menu.click()

        try:
            self.page.wait_for_load_state("networkidle")
        except Exception:
            pass

        self.page.wait_for_timeout(5000)

        print("Backup & Restore page opened successfully.")

    # ==============================================================
    # BACKUP & RESTORE - FILE SELECTION
    # ==============================================================

    def select_file_manually(self):

        print("\nWaiting for manual file selection...")

        self.file_input.click()

        # Allow user to select file manually
        self.page.wait_for_timeout(60000)

        files_count = self.file_input.evaluate(
            """
            element => element.files ? element.files.length : 0
            """
        )

        if files_count == 0:
            raise Exception("No configuration file selected.")

        print("Configuration file selected successfully.")

        # ----------------------------------------------------------
        # WAIT 10 SECONDS AFTER FILE SELECTION
        # ----------------------------------------------------------
        print("\nWaiting 10 seconds after file selection...")

        self.page.wait_for_timeout(10000)

        print("10 seconds wait completed.")

    # ==============================================================
    # BACKUP & RESTORE - MANUAL SWITCH SELECTION
    # ==============================================================

    def select_device(self):

        print("\n" + "=" * 80)
        print("WAITING FOR MANUAL SWITCH SELECTION")
        print("=" * 80)

        print(
            "\nPlease select the required switch manually "
            "from the Backup & Restore page."
        )

        print(
            "You can select ANY switch."
        )

        print(
            "Automation will continue after the switch is selected."
        )

        # ----------------------------------------------------------
        # Wait until any Backup & Restore device checkbox
        # is selected manually.
        #
        # This does NOT use a hard-coded switch number.
        # ----------------------------------------------------------
        self.page.wait_for_function(
            """
            () => {
                const checkboxes = document.querySelectorAll(
                    'input[type="checkbox"]'
                );

                return Array.from(checkboxes).some(
                    checkbox => checkbox.checked
                );
            }
            """,
            timeout=300000
        )

        print("\nSwitch selected successfully.")

    # ==============================================================
    # BACKUP & RESTORE - SAVE
    # ==============================================================

    def click_save(self):

        print("\nClicking Save...")

        self.save_button.click()

        print("Save button clicked successfully.")

        try:
            self.restore_button.wait_for(
                state="visible",
                timeout=15000
            )
        except Exception:
            print("Restore confirmation popup did not appear.")
            raise

        print("Restore confirmation popup appeared.")

    # ==============================================================
    # BACKUP & RESTORE - CONFIRM
    # ==============================================================

    def confirm_restore(self):

        print("\nConfirming Restore...")

        self.restore_button.click()

        print("Restore button clicked successfully.")

        self.page.wait_for_timeout(10000)

        print("Restore operation completed successfully.")

    # ------------------------------------------------------------------
    # BULK PORT CONFIGURATION
    # ------------------------------------------------------------------

    def wait_for_bulk_switch_selection(self):

        print("\n" + "=" * 80)
        print("WAITING FOR BULK PORT CONFIGURATION SWITCH SELECTION")
        print("=" * 80)

        print(
            "\nPlease select the required switch/port checkbox(es) "
            "manually from the page."
        )

        print(
            "Automation will automatically continue once "
            "at least one checkbox is selected."
        )

        # Wait until user selects at least one checkbox.
        self.page.wait_for_function(
            """
            () => {
                const checkboxes =
                    document.querySelectorAll(
                        'input[name="MultiplePort[]"]:checked'
                    );

                return checkboxes.length > 0;
            }
            """,
            timeout=300000
        )

        selected_count = self.bulk_switch_checkboxes.evaluate_all(
            """
            elements =>
                elements.filter(element => element.checked).length
            """
        )

        print(
            f"\nDetected {selected_count} selected "
            f"Bulk Port Configuration checkbox(es)."
        )

        # Extract selected switch information.
        selected_switches = []

        selected_elements = self.page.locator(
            'input[name="MultiplePort[]"]:checked'
        )

        count = selected_elements.count()

        for index in range(count):

            checkbox = selected_elements.nth(index)

            data_value3 = checkbox.get_attribute(
                "data-value3"
            )

            value = checkbox.get_attribute(
                "value"
            )

            port_number = checkbox.get_attribute(
                "data-portvalue"
            )

            selected_switches.append({
                "data-value3": data_value3,
                "interface": value,
                "port_number": port_number
            })

        print("\nSelected checkbox details:")

        for item in selected_switches:
            print(
                f"  Interface    : {item['interface']}"
            )
            print(
                f"  Port Number   : {item['port_number']}"
            )
            print(
                f"  Switch Data   : {item['data-value3']}"
            )

        return selected_switches

    def open_bulk_port_configuration(self):

        print("\n" + "=" * 80)
        print("OPENING BULK PORT CONFIGURATION")
        print("=" * 80)

        self.bulk_port_configuration_menu.click()

        try:
            self.page.wait_for_load_state("networkidle")
        except Exception:
            pass

        self.page.wait_for_timeout(5000)

        print(
            "Bulk Port Configuration page opened successfully."
        )