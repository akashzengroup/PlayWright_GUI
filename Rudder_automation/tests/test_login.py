import sys
from pathlib import Path


# ==============================================================
# PROJECT ROOT
# ==============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parents[2]
)

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT)
    )


import pytest


from Rudder_automation.config.config import (
    RUDDER_URL,
    USERNAME,
    PASSWORD
)

from Rudder_automation.pages.login_page import (
    LoginPage
)

from Rudder_automation.pages.device_page import (
    DevicePage
)

from Rudder_automation.pages.wired_page import (
    WiredPage
)

from Rudder_automation.pages.bulk_port_configuration_page import (
    BulkPortConfigurationPage
)

from Rudder_automation.pages.site_page import (
    SitePage
)

from Rudder_automation.utils.api_logger import (
    APILogger
)

from Rudder_automation.utils.excel_report import (
    ExcelReport
)


def test_login(page):

    # ==============================================================
    # PAGE OBJECTS
    # ==============================================================

    login_page = LoginPage(page)

    device_page = DevicePage(page)

    wired_page = WiredPage(page)

    bulk_port_page = (
        BulkPortConfigurationPage(page)
    )

    site_page = SitePage(page)

    # ==============================================================
    # EXCEL REPORT
    # ==============================================================

    excel_report = ExcelReport()

    # ==============================================================
    # API LOGGER
    # ==============================================================

    api_logger = APILogger(
        excel_report
    )

    # ==============================================================
    # INITIAL TEST ID
    # ==============================================================

    test_id = "TC_001"

    api_logger.set_test_id(
        test_id
    )

    # ==============================================================
    # START API LOGGER
    #
    # ALL APIs will go into:
    #
    #     API Details
    #
    # No page-wise API sheets.
    # ==============================================================

    api_logger.setup(
        page
    )

    try:

        # ==========================================================
        # TC_001 - LOGIN
        # ==========================================================

        test_id = "TC_001"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_001 - LOGIN")
        print("=" * 80)

        print(
            "Entering username..."
        )

        login_page.open(
            RUDDER_URL
        )

        login_page.login(
            USERNAME,
            PASSWORD
        )

        print(
            "Login completed."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Login",
            expected_result=(
                "User should login successfully"
            ),
            actual_result=(
                "Login successful"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_002 - DEVICE
        # ==========================================================

        test_id = "TC_002"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_002 - DEVICE")
        print("=" * 80)

        device_page.open()

        print(
            "Device page opened successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Open Device Page",
            expected_result=(
                "Device page should open successfully"
            ),
            actual_result=(
                "Device page opened successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_003 - WIRED
        # ==========================================================

        test_id = "TC_003"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_003 - WIRED")
        print("=" * 80)

        wired_page.open_wired_menu()

        print(
            "Wired page opened successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Open Wired Page",
            expected_result=(
                "Wired page should open successfully"
            ),
            actual_result=(
                "Wired page opened successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_004 - BACKUP & RESTORE
        # ==========================================================

        test_id = "TC_004"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_004 - BACKUP & RESTORE")
        print("=" * 80)

        wired_page.open_backup_restore()

        print(
            "Backup & Restore page opened successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Open Backup & Restore",
            expected_result=(
                "Backup & Restore page should open successfully"
            ),
            actual_result=(
                "Backup & Restore page opened successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_005 - SELECT CONFIG FILE
        # ==========================================================

        test_id = "TC_005"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_005 - SELECT CONFIG FILE")
        print("=" * 80)

        wired_page.select_file_manually()

        print(
            "Configuration file selected successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Select Configuration File",
            expected_result=(
                "Configuration file should be selected"
            ),
            actual_result=(
                "Configuration file selected successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_006 - SELECT DEVICE
        # ==========================================================

        test_id = "TC_006"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_006 - SELECT DEVICE")
        print("=" * 80)

        wired_page.select_device()

        print(
            "Device selected successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Select Device",
            expected_result=(
                "Required device should be selected"
            ),
            actual_result=(
                "Device selected successfully."
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_007 - SAVE CONFIG
        # ==========================================================

        test_id = "TC_007"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_007 - SAVE CONFIG")
        print("=" * 80)

        wired_page.click_save()

        print(
            "Configuration saved successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Save Configuration",
            expected_result=(
                "Configuration should be saved successfully"
            ),
            actual_result=(
                "Configuration saved successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_008 - RESTORE
        # ==========================================================

        test_id = "TC_008"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_008 - RESTORE"
              )
        print("=" * 80)

        wired_page.confirm_restore()

        print(
            "Restore completed successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Restore Configuration",
            expected_result=(
                "Configuration should be restored successfully"
            ),
            actual_result=(
                "Restore completed successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_009 - BULK PORT CONFIGURATION
        # ==============================================================

        test_id = "TC_009"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_009 - BULK PORT CONFIGURATION")
        print("=" * 80)

        wired_page.open_bulk_port_configuration()

        print(
            "Bulk Port Configuration page opened successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Open Bulk Port Configuration",
            expected_result=(
                "Bulk Port Configuration page should open successfully"
            ),
            actual_result=(
                "Bulk Port Configuration page opened successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_010 - SELECT SWITCHES
        # ==========================================================

        test_id = "TC_010"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_010 - SELECT SWITCHES")
        print("=" * 80)

        selected_switches = (
            bulk_port_page.wait_for_switch_selection(
                stable_time=30,
                check_interval=0.5,
                timeout=600
            )
        )

        print(
            f"Selected switches: "
            f"{selected_switches}"
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Select Switches",
            expected_result=(
                "Required switch should be selected"
            ),
            actual_result=(
                "Switch selection completed successfully. "
                f"Selected switches: {selected_switches}"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_011 - CLICK BULK PORT CONFIGURATION
        # ==========================================================

        test_id = "TC_011"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_011 - CLICK BULK PORT CONFIGURATION")
        print("=" * 80)

        bulk_port_page.click_bulk_port_configuration()

        print(
            "Bulk Port Configuration opened successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Click Bulk Port Configuration",
            expected_result=(
                "Bulk Port Configuration should open successfully"
            ),
            actual_result=(
                "Bulk Port Configuration opened successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_012 - VERIFY CONFIGURATION PAGE
        # ==========================================================

        test_id = "TC_012"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_012 - VERIFY CONFIGURATION PAGE")
        print("=" * 80)

        bulk_port_page.verify_page_loaded()

        print(
            "Bulk Port Configuration page verified successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Verify Bulk Port Configuration Page",
            expected_result=(
                "Bulk Port Configuration page should be loaded"
            ),
            actual_result=(
                "Bulk Port Configuration page verified successfully"
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_013 - MANUAL USER CONFIGURATION
        # ==========================================================

        test_id = "TC_013"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_013 - MANUAL USER CONFIGURATION")
        print("=" * 80)

        bulk_port_page.wait_for_user_configuration()

        print(
            "User configuration completed successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Manual User Configuration",
            expected_result=(
                "User should complete the required configuration"
            ),
            actual_result=(
                "User configuration completed successfully."
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_014 - SAVE BULK PORT CONFIGURATION
        # ==========================================================

        test_id = "TC_014"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_014 - SAVE BULK PORT CONFIGURATION")
        print("=" * 80)

        bulk_port_page.click_save()

        print(
            "Bulk Port Configuration saved successfully."
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Save Bulk Port Configuration",
            expected_result=(
                "Bulk Port Configuration should be saved successfully"
            ),
            actual_result=(
                "Bulk Port Configuration saved successfully."
            ),
            status="PASS"
        )

        # ==========================================================
        # TC_015 - SITE -> SWITCH LIST
        # ==========================================================

        test_id = "TC_015"

        api_logger.set_test_id(
            test_id
        )

        print("\n" + "=" * 80)
        print("TC_015 - SITE -> SWITCH LIST")
        print("=" * 80)

        # ----------------------------------------------------------
        # OPEN SITE MENU
        # ----------------------------------------------------------

        site_page.open_site_menu()

        print(
            "Site menu opened successfully."
        )

        # ----------------------------------------------------------
        # SELECT SITE
        # ----------------------------------------------------------

        site_page.select_site()

        print(
            "Required site selected successfully."
        )

        # ----------------------------------------------------------
        # OPEN SWITCH MENU
        # ----------------------------------------------------------

        site_page.open_switch_menu()

        print(
            "Switch menu opened successfully."
        )

        # ----------------------------------------------------------
        # OPEN SWITCH LIST
        # ----------------------------------------------------------

        site_page.open_switch_list()

        switch_list_url = (
            site_page.wait_for_switch_list()
        )

        print(
            f"Switch List URL: "
            f"{switch_list_url}"
        )

        # ----------------------------------------------------------
        # CLICK SWITCH
        # ----------------------------------------------------------

        switch_dashboard_url = (
            site_page.click_switch_by_serial_number(
                "321173F96199"
            )
        )

        print(
            f"Switch Dashboard URL: "
            f"{switch_dashboard_url}"
        )

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Open Site → Switch List",
            expected_result=(
                "Switch List page should open successfully"
            ),
            actual_result=(
                f"Switch List page opened successfully. "
                f"Switch List URL: {switch_list_url}. "
                f"Switch Dashboard URL: {switch_dashboard_url}"
            ),
            status="PASS"
        )

        # ==========================================================
        # API RESULT
        # ==========================================================

        api_logger.show_result(
            "Site -> Switch List"
        )

        print("\n" + "=" * 80)
        print(
            "ALL TEST CASES COMPLETED SUCCESSFULLY"
        )
        print("=" * 80)

    except Exception as e:

        print("\n" + "=" * 80)
        print(
            "TEST EXECUTION FAILED"
        )
        print("=" * 80)

        print(
            f"Test ID : {test_id}"
        )

        print(
            f"Error   : {str(e)}"
        )

        print("=" * 80)

        excel_report.add_test_result(
            test_id=test_id,
            test_case="Test Execution",
            expected_result=(
                "Test case should execute successfully"
            ),
            actual_result=str(e),
            status="FAIL",
            details=str(e)
        )

        raise

    finally:

        # ==========================================================
        # ALWAYS GENERATE EXCEL
        # ==============================================================

        try:

            report_path = (
                excel_report.save_report()
            )

            print("\n" + "=" * 80)
            print(
                "FINAL EXCEL REPORT"
            )
            print("=" * 80)

            print(
                f"Report generated at:\n"
                f"{report_path}"
            )

            print("=" * 80)

        except Exception as report_error:

            print("\n" + "=" * 80)
            print(
                "EXCEL REPORT GENERATION FAILED"
            )
            print("=" * 80)

            print(
                f"Error: {report_error}"
            )

            print("=" * 80)

            raise