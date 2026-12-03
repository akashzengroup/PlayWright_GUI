import json
from collections import deque


class APILogger:

    def __init__(self, excel_report=None):
        self.api_count = 0
        self.websocket_count = 0

        self.excel_report = excel_report
        self.current_test_id = None

        # Keep every request until its matching response is received.
        # API NAME is taken ONLY from the outgoing WebSocket request:
        # rawRpc -> params -> uid
        self.pending_api_requests = deque()
        self.api_request_map = {}

        self.processed_response_ids = set()

    def set_test_id(self, test_id):
        self.current_test_id = test_id

    def reset(self):
        self.api_count = 0
        self.websocket_count = 0
        self.pending_api_requests.clear()
        self.api_request_map.clear()
        self.processed_response_ids.clear()

    def setup(self, page):

        def on_websocket(websocket):
            self.websocket_count += 1

            print("\n" + "=" * 100)
            print("WebSocket connected:")
            print(websocket.url)
            print("=" * 100)

            def on_frame_sent(payload):
                try:
                    messages = self.parse_socket_message(payload)

                    for message in messages:
                        request = self.extract_api_request(message)

                        if not request:
                            continue

                        # IMPORTANT:
                        # API Name is taken from the outgoing request UID.
                        # Example:
                        # rawRpc.params.uid = Agent.Switch.Get.InterfacesCounterTable
                        api_name = request["api_name"]

                        client_message_id = request.get("client_message_id")
                        request_body = request.get("request_body")

                        record = {
                            "api_name": api_name,
                            "client_message_id": client_message_id,
                            "request_body": request_body,
                            "test_id": self.current_test_id,
                            "page_name": self.get_current_page_name(page),
                        }

                        self.api_count += 1
                        self.pending_api_requests.append(record)

                        if client_message_id:
                            self.api_request_map[client_message_id] = record

                        print("\n" + "-" * 100)
                        print("API REQUEST")
                        print(f"Test ID   : {self.current_test_id}")
                        print(f"API Name  : {api_name}")
                        print(f"Message ID: {client_message_id}")
                        print("Request JSON:")
                        print(self.pretty_json(request_body))
                        print("-" * 100)

                except Exception as exc:
                    print(f"[APILogger] Error processing WebSocket sent frame: {exc}")

            def on_frame_received(payload):
                try:
                    messages = self.parse_socket_message(payload)

                    for message in messages:
                        response = self.extract_api_response(message)

                        if not response:
                            continue

                        response_body = response.get("response_body")

                        if response_body is None:
                            continue

                        client_message_id = response.get("client_message_id")

                        # -----------------------------------------------------------------
                        # MATCH RESPONSE TO THE ORIGINAL REQUEST.
                        #
                        # Priority:
                        #   1. clientMessageId, if available
                        #   2. FIFO request queue
                        #
                        # We DO NOT take API name from the response for Excel.
                        # API name always comes from the original request's uid.
                        # -----------------------------------------------------------------
                        request_record = None

                        if client_message_id:
                            request_record = self.api_request_map.get(client_message_id)

                        if request_record is not None:
                            self.remove_pending_request(request_record)
                        else:
                            request_record = self.get_next_pending_request()

                        if request_record:
                            api_name = request_record.get("api_name") or "Unknown API"
                            request_body = request_record.get("request_body")
                            test_id = (
                                request_record.get("test_id")
                                or self.current_test_id
                            )
                        else:
                            # This should happen only when a response is received
                            # without a corresponding captured request.
                            api_name = "Unknown API"
                            request_body = {}
                            test_id = self.current_test_id

                            print("\n[APILogger WARNING]")
                            print("Response received but matching request was not found.")
                            print("Therefore API Name cannot be recovered from this response.")

                        response_key = self.make_response_key(
                            client_message_id,
                            response_body,
                        )

                        if response_key in self.processed_response_ids:
                            continue

                        self.processed_response_ids.add(response_key)

                        status = self.get_api_status(response_body)

                        print("\n" + "-" * 100)
                        print("API RESPONSE")
                        print(f"Test ID   : {test_id}")
                        print(f"API Name  : {api_name}")
                        print(f"Message ID: {client_message_id}")
                        print(f"Status    : {status}")
                        print("Response JSON:")
                        print(self.pretty_json(response_body))
                        print("-" * 100)

                        if self.excel_report:
                            self.excel_report.add_api_result(
                                test_id=test_id or "N/A",
                                api_name=api_name,
                                request_body=(
                                    request_body
                                    if request_body is not None
                                    else {}
                                ),
                                response_body=response_body,
                                status=status,
                                page_name=request_record.get("page_name") if request_record else self.get_current_page_name(page),
                            )

                except Exception as exc:
                    print(f"[APILogger] Error processing WebSocket received frame: {exc}")

            websocket.on("framesent", on_frame_sent)
            websocket.on("framereceived", on_frame_received)

        page.on("websocket", on_websocket)

    # -------------------------------------------------------------------------
    # CURRENT PAGE DETECTION
    # -------------------------------------------------------------------------

    def get_current_page_name(self, page):
        """
        Detect the currently visible Rudder switch page without changing
        the existing API capture flow.
        """
        try:
            # Prefer the active/selected navigation item.
            texts = page.locator(
                "a.active, li.active a, .nav-link.active, [aria-current='page']"
            ).all_inner_texts()
            for text in texts:
                value = " ".join(str(text).split()).strip()
                if value and value.lower() not in {"home", "dashboard"}:
                    return value
        except Exception:
            pass

        try:
            # Switch pages commonly expose their page name as a heading.
            texts = page.locator("h1, h2, h3").all_inner_texts()
            for text in texts:
                value = " ".join(str(text).split()).strip()
                if value:
                    return value
        except Exception:
            pass

        try:
            from urllib.parse import urlparse
            path = urlparse(page.url).path
            parts = [part for part in path.split("/") if part]
            if parts:
                value = parts[-1].replace("_", " ").replace("-", " ").strip()
                if value and not value.isdigit():
                    return value.title()
        except Exception:
            pass

        return "Unknown Page"

    # -------------------------------------------------------------------------
    # SOCKET.IO / WEBSOCKET PARSING
    # -------------------------------------------------------------------------

    def parse_socket_message(self, payload):
        if payload is None:
            return []

        try:
            if isinstance(payload, bytes):
                payload = payload.decode("utf-8", errors="replace")

            payload = str(payload).strip()

            if not payload:
                return []

            # Socket.IO event packet:
            # 42["event", { ... }]
            if payload.startswith("42"):
                parsed = json.loads(payload[2:])
                return self.extract_dict_messages(parsed)

            # Socket.IO heartbeat / connect / disconnect packets.
            if payload in ("2", "3", "40", "41"):
                return []

            parsed = json.loads(payload)
            return self.extract_dict_messages(parsed)

        except Exception:
            return []

    def extract_dict_messages(self, data):
        """
        Extract actual JSON message dictionaries from Socket.IO payloads.

        Rudder commonly sends frames like:

            42["new message", "{\"clientMessageId\":...,
               \"rawRpc\":{\"params\":{\"uid\":\"Agent.Switch...\"}}}"]

        After the first json.loads(), the second item is STILL a JSON string.
        Therefore we must decode nested JSON strings too.
        """
        messages = []

        if isinstance(data, dict):
            messages.append(data)
            return messages

        if isinstance(data, str):
            text = data.strip()

            if not text:
                return messages

            try:
                decoded = json.loads(text)
            except Exception:
                return messages

            return self.extract_dict_messages(decoded)

        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    messages.append(item)

                elif isinstance(item, (list, str)):
                    messages.extend(self.extract_dict_messages(item))

        return messages

    # -------------------------------------------------------------------------
    # OUTGOING REQUEST
    # -------------------------------------------------------------------------

    def extract_api_request(self, data):
        if not isinstance(data, dict):
            return None

        # The request can arrive in different wrappers, but the API name
        # MUST always come from the request-side rawRpc.params.uid.
        # Do not use the response message/result for API Name.
        raw_rpc = data.get("rawRpc")

        # Some Rudder WebSocket frames wrap the actual request JSON inside
        # a string field (for example: ["new message", "{...rawRpc...}"]).
        # extract_dict_messages() normally unwraps this, but keep this
        # normalization here as a safe final step.
        raw_rpc = self.normalize_json_object(raw_rpc)

        if not isinstance(raw_rpc, dict):
            # If rawRpc is wrapped one level deeper, locate rawRpc only
            # inside this REQUEST message. This does not inspect responses.
            raw_rpc = self.find_value_recursive(data, {"rawRpc"})
            raw_rpc = self.normalize_json_object(raw_rpc)

        if not isinstance(raw_rpc, dict):
            return None

        params = raw_rpc.get("params")
        params = self.normalize_json_object(params)

        if not isinstance(params, dict):
            return None

        # EXACT SOURCE FOR API NAME:
        # rawRpc -> params -> uid
        api_name = params.get("uid")

        # Keep this fallback inside rawRpc only.
        if not api_name:
            api_name = self.find_value_recursive(raw_rpc, {"uid"})

        if not api_name:
            return None

        client_message_id = (
            params.get("clientMessageId")
            or params.get("client_message_id")
            or data.get("clientMessageId")
            or data.get("client_message_id")
        )

        return {
            "api_name": str(api_name),
            "client_message_id": (
                str(client_message_id)
                if client_message_id is not None
                else None
            ),
            # Keep the COMPLETE params object as request JSON.
            "request_body": params,
        }

    # -------------------------------------------------------------------------
    # JSON NORMALIZATION
    # -------------------------------------------------------------------------

    def normalize_json_object(self, value):
        """Decode JSON when a WebSocket field arrives as a JSON string."""

        if isinstance(value, (dict, list)):
            return value

        if isinstance(value, str):
            text = value.strip()

            if not text:
                return value

            try:
                return json.loads(text)
            except Exception:
                return value

        return value

    # -------------------------------------------------------------------------
    # INCOMING RESPONSE
    # -------------------------------------------------------------------------

    def extract_api_response(self, data):
        if not isinstance(data, dict):
            return None

        if "message" not in data:
            return None

        message = data.get("message")

        client_message_id = (
            data.get("clientMessageId")
            or data.get("client_message_id")
        )

        # Some responses may carry the ID deeper inside rawRpc.
        if client_message_id is None:
            raw_rpc = data.get("rawRpc")

            if isinstance(raw_rpc, dict):
                params = raw_rpc.get("params")

                if isinstance(params, dict):
                    client_message_id = (
                        params.get("clientMessageId")
                        or params.get("client_message_id")
                    )

        # If the message itself contains the client ID, find it recursively.
        if client_message_id is None:
            client_message_id = self.find_value_recursive(
                message,
                {
                    "clientMessageId",
                    "client_message_id",
                },
            )

        if isinstance(message, (dict, list)):
            response_body = message

        elif isinstance(message, str):
            message = message.strip()

            if not message:
                return None

            try:
                response_body = json.loads(message)
            except Exception:
                response_body = message

        else:
            response_body = message

        return {
            "client_message_id": (
                str(client_message_id)
                if client_message_id is not None
                else None
            ),
            "response_body": response_body,
        }

    # -------------------------------------------------------------------------
    # REQUEST QUEUE MATCHING
    # -------------------------------------------------------------------------

    def get_next_pending_request(self):
        while self.pending_api_requests:
            record = self.pending_api_requests.popleft()

            if record:
                client_id = record.get("client_message_id")

                if client_id:
                    self.api_request_map.pop(client_id, None)

                return record

        return None

    def remove_pending_request(self, target):
        kept = deque()

        while self.pending_api_requests:
            current = self.pending_api_requests.popleft()

            if current is not target:
                kept.append(current)

        self.pending_api_requests = kept

        client_id = target.get("client_message_id")

        if client_id:
            self.api_request_map.pop(client_id, None)

    # -------------------------------------------------------------------------
    # RESPONSE DEDUPLICATION
    # -------------------------------------------------------------------------

    def make_response_key(self, client_message_id, response_body):
        if client_message_id:
            return f"client:{client_message_id}"

        try:
            raw = json.dumps(
                response_body,
                sort_keys=True,
                ensure_ascii=False,
                default=str,
            )
            return f"body:{hash(raw)}"

        except Exception:
            return f"object:{id(response_body)}"

    # -------------------------------------------------------------------------
    # STATUS
    # -------------------------------------------------------------------------

    def get_api_status(self, response_data):
        if isinstance(response_data, dict):

            if response_data.get("error"):
                return "FAIL"

            if response_data.get("success") is False:
                return "FAIL"

            result = response_data.get("result")

            if isinstance(result, dict):

                if result.get("error"):
                    return "FAIL"

                result_status = str(
                    result.get("status", "")
                ).lower()

                if result_status in (
                    "fail",
                    "failed",
                    "error",
                ):
                    return "FAIL"

        return "PASS"

    # -------------------------------------------------------------------------
    # JSON FORMATTING
    # -------------------------------------------------------------------------

    def pretty_json(self, value):
        if value is None:
            return ""

        if isinstance(value, str):
            try:
                parsed = json.loads(value)

                return json.dumps(
                    parsed,
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                )

            except Exception:
                return value

        try:
            return json.dumps(
                value,
                indent=2,
                ensure_ascii=False,
                default=str,
            )

        except Exception:
            return str(value)

    # -------------------------------------------------------------------------
    # RECURSIVE VALUE SEARCH
    # -------------------------------------------------------------------------

    def find_value_recursive(self, value, keys):
        """Find the first value for any key in a nested dict/list."""

        if isinstance(value, dict):
            for key in keys:
                if key in value and value.get(key) is not None:
                    return value.get(key)

            for nested_value in value.values():
                found = self.find_value_recursive(
                    nested_value,
                    keys,
                )

                if found is not None:
                    return found

        elif isinstance(value, list):
            for item in value:
                found = self.find_value_recursive(
                    item,
                    keys,
                )

                if found is not None:
                    return found

        return None

    # -------------------------------------------------------------------------
    # RESULT
    # -------------------------------------------------------------------------

    def show_result(self, test_name=""):
        print("\n" + "=" * 100)
        print(f"API LOGGER RESULT {test_name}")
        print(f"WebSocket connections : {self.websocket_count}")
        print(f"API requests captured : {self.api_count}")
        print(f"Pending API requests  : {len(self.pending_api_requests)}")
        print("=" * 100)
