import json
import time

from playwright.sync_api import Page


class BulkPortConfigurationPage:

    def __init__(self, page: Page):

        self.page = page

        self.switch_checkboxes = page.locator(
            'input[name="MultiplePort[]"]'
        )

        self.selected_checkboxes = page.locator(
            'input[name="MultiplePort[]"]:checked'
        )

        self.bulk_port_configuration_button = page.locator(
            'xpath=//*[@id="editBtn"]'
        )

        self.save_button = page.locator(
            'xpath=//*[@id="updateData"]'
        )

    # ==================================================
    # WAIT FOR MANUAL SWITCH SELECTION
    # ==================================================

    def wait_for_switch_selection(
        self,
        stable_time=30,
        check_interval=0.5,
        timeout=600
    ):
        """
        Wait for user to manually select required switches.

        No Playwright Inspector.
        No page.pause().
        No terminal input().

        The automation monitors the actual selected checkbox
        identities. Whenever the selection changes, the
        stable timer is reset.

        After the selection remains unchanged for
        stable_time seconds, automation continues.

        Default:
            stable_time = 30 seconds
            timeout     = 600 seconds / 10 minutes
        """

        print("\n" + "=" * 80)
        print("SWITCH SELECTION")
        print("=" * 80)

        print(
            "\nPlease select ALL required switches."
        )

        print(
            "You can take your time to select multiple switches."
        )

        print(
            "Do NOT click Bulk Port Configuration manually."
        )

        print(
            f"After the last selection, keep the selection "
            f"unchanged for {stable_time} seconds."
        )

        print(
            "Automation will then continue automatically."
        )

        print(
            f"Maximum selection waiting time: "
            f"{timeout // 60} minutes."
        )

        start_time = time.time()

        previous_selection_signature = None
        stable_since = None

        while True:

            current_selection_signature = (
                self._get_selection_signature()
            )

            # ==================================================
            # SELECTION CHANGED
            # ==================================================

            if (
                current_selection_signature
                != previous_selection_signature
            ):

                previous_selection_signature = (
                    current_selection_signature
                )

                stable_since = time.time()

                selected_count = (
                    self.selected_checkboxes.count()
                )

                print(
                    "\n" + "-" * 80
                )

                print(
                    f"Selected checkbox count: "
                    f"{selected_count}"
                )

                if selected_count > 0:

                    selected_switches = (
                        self.get_selected_switches(
                            print_details=False
                        )
                    )

                    print(
                        f"Unique switch(es) selected: "
                        f"{len(selected_switches)}"
                    )

                    print(
                        "You can continue selecting more switches..."
                    )

                else:

                    print(
                        "No switch selected yet."
                    )

            # ==================================================
            # CHECK STABLE SELECTION
            # ==================================================

            if (
                current_selection_signature
                and stable_since
            ):

                stable_duration = (
                    time.time() - stable_since
                )

                print(
                    f"\rWaiting for selection completion... "
                    f"{stable_duration:.1f}/"
                    f"{stable_time}s",
                    end="",
                    flush=True
                )

                if stable_duration >= stable_time:

                    print(
                        "\n\nSwitch selection completed."
                    )

                    break

            # ==================================================
            # MAXIMUM TIMEOUT
            # ==================================================

            elapsed_total = (
                time.time() - start_time
            )

            if elapsed_total >= timeout:

                raise Exception(
                    "Timeout while waiting for switch selection."
                )

            time.sleep(
                check_interval
            )

        # ==================================================
        # FINAL SELECTED SWITCH DETAILS
        # ==================================================

        selected_switches = (
            self.get_selected_switches(
                print_details=True
            )
        )

        selected_count = (
            self.selected_checkboxes.count()
        )

        if selected_count == 0:

            raise Exception(
                "No switch checkbox selected."
            )

        if not selected_switches:

            raise Exception(
                "Unable to identify selected switch details."
            )

        print(
            "\n" + "=" * 80
        )

        print(
            f"Final selected checkbox count : "
            f"{selected_count}"
        )

        print(
            f"Total unique switches selected: "
            f"{len(selected_switches)}"
        )

        print(
            "=" * 80
        )

        return len(selected_switches)

    # ==================================================
    # GET CURRENT SELECTION SIGNATURE
    # ==================================================

    def _get_selection_signature(self):

        selected_elements = (
            self.selected_checkboxes
        )

        count = selected_elements.count()

        if count == 0:
            return ()

        selection = []

        for index in range(count):

            checkbox = (
                selected_elements.nth(index)
            )

            data_value3 = (
                checkbox.get_attribute(
                    "data-value3"
                )
                or ""
            )

            interface = (
                checkbox.get_attribute(
                    "value"
                )
                or ""
            )

            port_number = (
                checkbox.get_attribute(
                    "data-portvalue"
                )
                or ""
            )

            checkbox_id = (
                checkbox.get_attribute(
                    "id"
                )
                or ""
            )

            selection.append(
                (
                    checkbox_id,
                    data_value3,
                    interface,
                    port_number
                )
            )

        return tuple(
            sorted(selection)
        )

    # ==================================================
    # GET SELECTED SWITCH DETAILS
    # ==================================================

    def get_selected_switches(
        self,
        print_details=True
    ):

        selected_elements = (
            self.selected_checkboxes
        )

        count = (
            selected_elements.count()
        )

        switches = {}

        for index in range(count):

            checkbox = (
                selected_elements.nth(index)
            )

            data_value3 = (
                checkbox.get_attribute(
                    "data-value3"
                )
            )

            interface = (
                checkbox.get_attribute(
                    "value"
                )
            )

            port_number = (
                checkbox.get_attribute(
                    "data-portvalue"
                )
            )

            try:

                data = json.loads(
                    data_value3
                )

                sr_no = data.get(
                    "srNo"
                )

            except (
                TypeError,
                json.JSONDecodeError
            ):

                sr_no = data_value3

            if sr_no:

                if sr_no not in switches:

                    switches[sr_no] = []

                switches[sr_no].append({
                    "interface": interface,
                    "port_number": port_number
                })

        # ==================================================
        # PRINT DETAILS
        # ==================================================

        if print_details:

            print(
                "\n" + "-" * 80
            )

            print(
                "SELECTED SWITCH DETAILS"
            )

            print(
                "-" * 80
            )

            for sr_no, ports in switches.items():

                print(
                    f"\nSwitch Serial Number: "
                    f"{sr_no}"
                )

                for port in ports:

                    print(
                        f"  Interface   : "
                        f"{port['interface']}"
                    )

                    print(
                        f"  Port Number : "
                        f"{port['port_number']}"
                    )

            print(
                "-" * 80
            )

        return switches

    # ==================================================
    # CLICK BULK PORT CONFIGURATION
    # ==================================================

    def click_bulk_port_configuration(self):

        print("\n" + "=" * 80)
        print("OPENING BULK PORT CONFIGURATION")
        print("=" * 80)

        if (
            self.selected_checkboxes.count()
            == 0
        ):

            raise Exception(
                "Please select at least one switch."
            )

        self.bulk_port_configuration_button.wait_for(
            state="visible",
            timeout=30000
        )

        self.bulk_port_configuration_button.click()

        print(
            "Bulk Port Configuration button clicked successfully."
        )

        try:

            self.page.wait_for_load_state(
                "networkidle",
                timeout=30000
            )

        except Exception:
            pass

        self.verify_page_loaded()

    # ==================================================
    # VERIFY CONFIGURATION PAGE
    # ==================================================

    def verify_page_loaded(self):

        print("\n" + "=" * 80)
        print("VERIFYING BULK PORT CONFIGURATION PAGE")
        print("=" * 80)

        self.save_button.wait_for(
            state="visible",
            timeout=30000
        )

        print(
            "Bulk Port Configuration page loaded successfully."
        )

    # ==================================================
    # MANUAL USER CONFIGURATION
    # ==================================================

    def wait_for_user_configuration(self):

        print("\n" + "=" * 80)
        print("MANUAL PORT CONFIGURATION")
        print("=" * 80)

        print(
            "\nPlease configure all required "
            "port features manually."
        )

        print(
            "After completing the configuration, "
            "press F8 inside the browser."
        )

        print(
            "Do NOT close the browser."
        )

        print(
            "Do NOT use Playwright Inspector."
        )

        print(
            "Automation will continue automatically "
            "after F8."
        )

        # ==================================================
        # CREATE BROWSER-SIDE COMPLETION FLAG
        # ==================================================

        self.page.evaluate("""
            () => {

                window.__bulkPortConfigCompleted = false;

                window.__bulkPortConfigKeyHandler = (event) => {

                    if (event.key === "F8") {

                        window.__bulkPortConfigCompleted = true;

                    }
                };

                window.addEventListener(
                    "keydown",
                    window.__bulkPortConfigKeyHandler
                );
            }
        """)

        # ==================================================
        # WAIT FOR F8
        # ==================================================

        self.page.wait_for_function(
            """
            () =>
                window.__bulkPortConfigCompleted === true
            """,
            timeout=600000
        )

        # ==================================================
        # REMOVE KEY EVENT LISTENER
        # ==================================================

        self.page.evaluate("""
            () => {

                if (
                    window.__bulkPortConfigKeyHandler
                ) {

                    window.removeEventListener(
                        "keydown",
                        window.__bulkPortConfigKeyHandler
                    );

                    window.__bulkPortConfigKeyHandler = null;
                }
            }
        """)

        print(
            "\nUser configuration completed."
        )

    # ==================================================
    # SAVE CONFIGURATION
    # ==================================================

    def click_save(self):

        print("\n" + "=" * 80)
        print("SAVING BULK PORT CONFIGURATION")
        print("=" * 80)

        self.save_button.wait_for(
            state="visible",
            timeout=30000
        )

        self.save_button.click()

        print(
            "Save button clicked successfully."
        )

        self.page.wait_for_timeout(
            10000
        )

        print(
            "Bulk Port Configuration "
            "save operation completed."
        )