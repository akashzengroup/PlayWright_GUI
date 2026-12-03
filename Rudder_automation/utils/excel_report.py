import json
from pathlib import Path
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import (
    Font,
    Alignment,
    Border,
    Side,
)
from openpyxl.utils import get_column_letter


class ExcelReport:

    # Excel's maximum text length for one cell.
    EXCEL_CELL_LIMIT = 32767

    # Keep the visible response manageable while showing ALL data.
    # Long JSON is continued on the next row.
    LINES_PER_ROW = 28

    def __init__(self):
        self.results = []
        self.api_results = []

    # ==============================================================
    # TEST RESULT
    # ==============================================================

    def add_test_result(
        self,
        test_id=None,
        test_case=None,
        expected_result=None,
        actual_result=None,
        status=None,
        duration=None,
        remarks=None,
        test_name=None,
        details=None,
        **kwargs
    ):
        if test_case is None:
            test_case = (
                test_name
                or ""
            )

        if remarks is None:
            remarks = (
                details
                or ""
            )

        self.results.append({
            "test_id": test_id or "",
            "test_case": test_case or "",
            "expected_result": (
                expected_result or ""
            ),
            "actual_result": (
                actual_result or ""
            ),
            "status": status or "",
            "duration": duration or "",
            "remarks": remarks or "",
        })

    # ==============================================================
    # API RESULT
    # ==============================================================

    def add_api_result(
        self,
        test_id=None,
        api_name=None,
        request_body=None,
        response_body=None,
        status=None,
        page_name=None,
        **kwargs
    ):
        # Store the object exactly as received by the logger.
        # Do not reduce response to result/message/data.
        self.api_results.append({
            "test_id": test_id or "",
            "api_name": api_name or "",
            "request_body": (
                request_body
                if request_body is not None
                else {}
            ),
            "response_body": (
                response_body
                if response_body is not None
                else {}
            ),
            "status": status or "",
            "page_name": page_name or "Unknown Page",
        })

        print(
            f"[EXCEL] API captured: "
            f"{api_name or ''} | "
            f"Test: {test_id or ''} | "
            f"Status: {status or ''}"
        )

    # ==============================================================
    # JSON FORMAT
    # ==============================================================

    def format_json(
        self,
        value
    ):
        if value is None:
            return ""

        if isinstance(
            value,
            str
        ):
            try:
                parsed = json.loads(
                    value
                )

                return json.dumps(
                    parsed,
                    indent=2,
                    ensure_ascii=False,
                    default=str
                )

            except Exception:
                # Keep the complete string.
                return value

        try:
            return json.dumps(
                value,
                indent=2,
                ensure_ascii=False,
                default=str
            )

        except Exception:
            return str(
                value
            )

    # ==============================================================
    # EXCEL CELL CHUNKS
    # ==============================================================

    def split_for_excel(
        self,
        text
    ):
        """
        Split without dropping characters.

        First split by JSON lines so the response remains readable.
        If one individual line itself exceeds Excel's 32,767-character
        limit, split that line by characters.
        """

        if text is None:
            return [""]

        text = str(text)

        if not text:
            return [""]

        lines = text.splitlines(
            keepends=True
        )

        if not lines:
            lines = [text]

        chunks = []
        current_lines = []
        current_length = 0

        for line in lines:

            # If one line itself is larger than the Excel cell limit,
            # split it directly.
            if len(line) > self.EXCEL_CELL_LIMIT:

                if current_lines:
                    chunks.append(
                        "".join(
                            current_lines
                        )
                    )

                    current_lines = []
                    current_length = 0

                start = 0

                while start < len(line):
                    end = (
                        start
                        + self.EXCEL_CELL_LIMIT
                    )

                    chunks.append(
                        line[start:end]
                    )

                    start = end

                continue

            # Keep the response readable by putting a limited number
            # of JSON lines in each Excel row.
            if (
                current_lines
                and (
                    len(current_lines)
                    >= self.LINES_PER_ROW
                    or (
                        current_length
                        + len(line)
                        > self.EXCEL_CELL_LIMIT
                    )
                )
            ):
                chunks.append(
                    "".join(
                        current_lines
                    )
                )

                current_lines = []
                current_length = 0

            current_lines.append(
                line
            )

            current_length += len(
                line
            )

        if current_lines:
            chunks.append(
                "".join(
                    current_lines
                )
            )

        return chunks or [""]

    # ==============================================================
    # INTERFACE DETECTION / FLATTENING
    # ==============================================================

    def is_interface_name(self, value):
        """
        Detect common switch interface names such as:
        gi1/0/1, gi1/0/2, te1/0/1, fa1/0/1, ge1/0/1, etc.
        """

        if not isinstance(value, str):
            return False

        value = value.strip().lower()

        prefixes = (
            "gi",
            "ge",
            "te",
            "fa",
            "eth",
            "ethernet",
            "port",
            "po",
            "mgmt",
            "lo",
            "loopback",
        )

        return value.startswith(prefixes)

    def find_interface_entries(self, value):
        """
        Find interface-specific response objects.

        Supported structures include:

        {
            "result": {
                "gi1/0/1": {...},
                "gi1/0/2": {...}
            }
        }

        and:

        {
            "result": [
                {
                    "interface": "gi1/0/1",
                    ...
                },
                {
                    "interface": "gi1/0/2",
                    ...
                }
            ]
        }

        The original response is NEVER modified.
        """

        entries = []

        def walk(node):

            if isinstance(node, dict):

                # Case 1:
                # interface is stored as a dictionary key.
                interface_key_items = []

                for key, child in node.items():
                    if self.is_interface_name(key):
                        interface_key_items.append(
                            (key, child)
                        )

                for interface_name, interface_data in interface_key_items:
                    entries.append(
                        (
                            interface_name,
                            interface_data
                        )
                    )

                # Case 2:
                # interface is stored inside the object.
                explicit_interface = None

                for key in (
                    "interface",
                    "interface_name",
                    "ifname",
                    "if_name",
                    "port_name",
                    "port",
                ):
                    candidate = node.get(key)

                    if self.is_interface_name(candidate):
                        explicit_interface = candidate
                        break

                if explicit_interface:
                    entries.append(
                        (
                            explicit_interface,
                            node
                        )
                    )

                # Continue recursively so nested interface structures
                # are also found.
                for key, child in node.items():

                    # Do not recurse into an interface-keyed object
                    # again as a separate generic search. Its complete
                    # object has already been captured above.
                    if (
                        self.is_interface_name(key)
                    ):
                        continue

                    walk(child)

            elif isinstance(node, list):

                for item in node:
                    walk(item)

        walk(value)

        # Remove duplicate object references while preserving order.
        unique = []
        seen = set()

        for interface_name, interface_data in entries:

            try:
                marker = (
                    interface_name,
                    id(interface_data)
                )

                if marker in seen:
                    continue

                seen.add(marker)

            except Exception:
                pass

            unique.append(
                (
                    interface_name,
                    interface_data
                )
            )

        return unique

    def extract_interface(
        self,
        response_body
    ):
        entries = self.find_interface_entries(
            response_body
        )

        if entries:
            return entries[0][0]

        return ""

    # ==============================================================
    # API ROWS
    # ==============================================================

    def get_api_response_rows(
        self,
        api_result
    ):
        test_id = api_result.get(
            "test_id",
            ""
        )

        api_name = api_result.get(
            "api_name",
            ""
        )

        request_body = api_result.get(
            "request_body",
            {}
        )

        response_body = api_result.get(
            "response_body",
            {}
        )

        status = api_result.get(
            "status",
            ""
        )

        request_json = self.format_json(
            request_body
        )

        # ----------------------------------------------------------
        # IMPORTANT:
        # If the response contains multiple interfaces, create one
        # separate Excel row for EACH interface.
        #
        # Example:
        #
        # gi1/0/1 -> one row
        # gi1/0/2 -> one row
        # gi1/0/3 -> one row
        #
        # Each row contains that interface's COMPLETE response.
        # ----------------------------------------------------------

        interface_entries = (
            self.find_interface_entries(
                response_body
            )
        )

        if interface_entries:

            rows = []

            first_interface = True

            for interface_name, interface_data in (
                interface_entries
            ):

                interface_response_json = (
                    self.format_json(
                        interface_data
                    )
                )

                request_chunks = (
                    self.split_for_excel(
                        request_json
                    )
                )

                response_chunks = (
                    self.split_for_excel(
                        interface_response_json
                    )
                )

                total_rows = max(
                    len(request_chunks),
                    len(response_chunks)
                )

                for index in range(
                    total_rows
                ):
                    rows.append([
                        (
                            test_id
                            if first_interface
                            and index == 0
                            else ""
                        ),
                        (
                            api_name
                            if first_interface
                            and index == 0
                            else ""
                        ),
                        (
                            interface_name
                            if index == 0
                            else ""
                        ),
                        (
                            request_chunks[index]
                            if index < len(
                                request_chunks
                            )
                            else ""
                        ),
                        (
                            response_chunks[index]
                            if index < len(
                                response_chunks
                            )
                            else ""
                        ),
                        (
                            status
                            if first_interface
                            and index == 0
                            else ""
                        ),
                    ])

                first_interface = False

            return rows

        # ----------------------------------------------------------
        # Normal API without interface-specific response.
        # ----------------------------------------------------------

        response_json = self.format_json(
            response_body
        )

        request_chunks = (
            self.split_for_excel(
                request_json
            )
        )

        response_chunks = (
            self.split_for_excel(
                response_json
            )
        )

        total_rows = max(
            len(request_chunks),
            len(response_chunks)
        )

        rows = []

        for index in range(
            total_rows
        ):
            rows.append([
                (
                    test_id
                    if index == 0
                    else ""
                ),
                (
                    api_name
                    if index == 0
                    else ""
                ),
                "",
                (
                    request_chunks[index]
                    if index < len(
                        request_chunks
                    )
                    else ""
                ),
                (
                    response_chunks[index]
                    if index < len(
                        response_chunks
                    )
                    else ""
                ),
                (
                    status
                    if index == 0
                    else ""
                ),
            ])

        return rows

    # ==============================================================
    # TEST SUMMARY
    # ==============================================================

    def create_test_summary_sheet(
        self,
        workbook
    ):
        sheet = workbook.create_sheet(
            "Test Summary"
        )

        headers = [
            "Test ID",
            "Test Case",
            "Expected Result",
            "Actual Result",
            "Status",
            "Duration",
            "Remarks",
        ]

        for column, header in enumerate(
            headers,
            start=1
        ):
            cell = sheet.cell(
                row=1,
                column=column,
                value=header
            )

            cell.font = Font(
                bold=True
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
            )

        row = 2

        for result in self.results:
            values = [
                result.get(
                    "test_id",
                    ""
                ),
                result.get(
                    "test_case",
                    ""
                ),
                result.get(
                    "expected_result",
                    ""
                ),
                result.get(
                    "actual_result",
                    ""
                ),
                result.get(
                    "status",
                    ""
                ),
                result.get(
                    "duration",
                    ""
                ),
                result.get(
                    "remarks",
                    ""
                ),
            ]

            for column, value in enumerate(
                values,
                start=1
            ):
                cell = sheet.cell(
                    row=row,
                    column=column,
                    value=value
                )

                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

            row += 1

        widths = {
            "A": 14,
            "B": 35,
            "C": 55,
            "D": 70,
            "E": 14,
            "F": 15,
            "G": 50,
        }

        for column, width in widths.items():
            sheet.column_dimensions[
                column
            ].width = width

        sheet.freeze_panes = "A2"

        self.apply_borders(
            sheet
        )

        return sheet

    # ==============================================================
    # API DETAILS
    # ==============================================================

    def create_api_details_sheet(
        self,
        workbook,
        sheet_name="API Details",
        page_filter=None
    ):
        sheet = workbook.create_sheet(
            sheet_name
        )

        headers = [
            "Test ID",
            "API Name",
            "Interface",
            "Request JSON",
            "Response JSON",
            "Status",
        ]

        for column, header in enumerate(
            headers,
            start=1
        ):
            cell = sheet.cell(
                row=1,
                column=column,
                value=header
            )

            cell.font = Font(
                bold=True
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
            )

        row = 2

        for api_result in self.api_results:

            if page_filter is not None and api_result.get("page_name") != page_filter:
                continue

            api_rows = (
                self.get_api_response_rows(
                    api_result
                )
            )

            for values in api_rows:

                for column, value in enumerate(
                    values,
                    start=1
                ):
                    cell = sheet.cell(
                        row=row,
                        column=column,
                        value=value
                    )

                    cell.alignment = Alignment(
                        vertical="top",
                        horizontal="left",
                        wrap_text=True,
                    )

                # Dynamic row height.
                # This is only for display; the actual cell value
                # remains complete.
                response_value = values[4] or ""
                request_value = values[3] or ""

                max_lines = max(
                    response_value.count(
                        "\n"
                    ) + 1,
                    request_value.count(
                        "\n"
                    ) + 1,
                )

                # Excel's practical maximum row height is ~409.
                # Keep enough height for the current chunk.
                calculated_height = min(
                    409,
                    max(
                        30,
                        max_lines * 15
                    )
                )

                sheet.row_dimensions[
                    row
                ].height = (
                    calculated_height
                )

                row += 1

        # Reference-style layout.
        sheet.column_dimensions[
            "A"
        ].width = 14

        sheet.column_dimensions[
            "B"
        ].width = 40

        sheet.column_dimensions[
            "C"
        ].width = 18

        sheet.column_dimensions[
            "D"
        ].width = 70

        sheet.column_dimensions[
            "E"
        ].width = 110

        sheet.column_dimensions[
            "F"
        ].width = 14

        sheet.freeze_panes = "A2"

        if sheet.max_row >= 1:
            sheet.auto_filter.ref = (
                f"A1:F{sheet.max_row}"
            )

        self.apply_borders(
            sheet
        )

        return sheet

    def make_excel_sheet_name(self, page_name, used_names):
        """Return a valid, unique Excel worksheet name (max 31 chars)."""
        import re

        name = re.sub(r"[\\/:*?\[\]]", " ", str(page_name or "Unknown Page"))
        name = " ".join(name.split()).strip() or "Unknown Page"
        base = name[:31]

        candidate = base
        counter = 2
        while candidate in used_names:
            suffix = f" ({counter})"
            candidate = f"{base[:31-len(suffix)]}{suffix}"
            counter += 1

        return candidate

    # ==============================================================
    # BORDERS
    # ==============================================================

    def apply_borders(
        self,
        sheet
    ):
        thin = Side(
            style="thin"
        )

        border = Border(
            left=thin,
            right=thin,
            top=thin,
            bottom=thin,
        )

        for row in sheet.iter_rows():
            for cell in row:
                cell.border = border

    # ==============================================================
    # GENERATE
    # ==============================================================

    def generate_report(
        self
    ):
        workbook = Workbook()

        default_sheet = (
            workbook.active
        )

        workbook.remove(
            default_sheet
        )

        self.create_test_summary_sheet(
            workbook
        )

        # Keep the existing API Details sheet unchanged in content.
        self.create_api_details_sheet(
            workbook,
            sheet_name="API Details"
        )

        # Create one additional sheet for each page captured by APILogger.
        # The page sheets use the exact same columns, interface handling,
        # complete JSON preservation, and formatting as API Details.
        page_names = []
        seen_pages = set()
        for api_result in self.api_results:
            page_name = str(api_result.get("page_name") or "Unknown Page").strip()
            if not page_name:
                page_name = "Unknown Page"
            if page_name not in seen_pages:
                seen_pages.add(page_name)
                page_names.append(page_name)

        used_sheet_names = {"Test Summary", "API Details"}
        for page_name in page_names:
            sheet_name = self.make_excel_sheet_name(page_name, used_sheet_names)
            used_sheet_names.add(sheet_name)
            self.create_api_details_sheet(
                workbook,
                sheet_name=sheet_name,
                page_filter=page_name
            )

        reports_dir = (
            Path(__file__).resolve().parents[2]
            / "reports"
        )

        reports_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = (
            datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )
        )

        report_path = (
            reports_dir
            / (
                "Rudder_Test_Report_"
                f"{timestamp}.xlsx"
            )
        )

        workbook.save(
            report_path
        )

        if not report_path.exists():
            raise RuntimeError(
                "Excel report was not generated."
            )

        if (
            report_path.stat().st_size
            == 0
        ):
            raise RuntimeError(
                "Generated Excel report is empty."
            )

        print(
            "\n"
            + "=" * 80
        )
        print(
            "EXCEL REPORT GENERATED"
        )
        print(
            "=" * 80
        )
        print(
            f"Report Path : {report_path}"
        )
        print(
            f"Test Rows   : "
            f"{len(self.results)}"
        )
        print(
            f"API Rows    : "
            f"{len(self.api_results)}"
        )
        print(
            "Sheets      : "
            "Test Summary, API Details + Page-wise API sheets"
        )
        print(
            "=" * 80
        )

        return str(
            report_path
        )

    # ==============================================================
    # SAVE
    # ==============================================================

    def save_report(
        self
    ):
        return self.generate_report()
