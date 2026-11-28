import sys
import json
import requests

# Base URL where partner group's Flask app is running
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 5000
BASE_URL = f"http://{DEFAULT_HOST}:{DEFAULT_PORT}"

# Terminal Formatting
BOLD = "\033[1m"
RESET = "\033[0m"


class ReservationAPIConsumerTester:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.results = []
        self.new_reservation_id = None

    def log_result(self, test_name, method, endpoint, status_code, expected_status, passed, response_data):
        self.results.append({
            "test_name": test_name,
            "method": method,
            "endpoint": endpoint,
            "status_code": status_code,
            "expected_status": expected_status,
            "passed": passed,
            "response": response_data
        })
        status_str = "PASS" if passed else "FAIL"
        print(f"[{status_str}] {method} {endpoint} -> Status Code: {status_code} (Expected: {expected_status})")

    def test_get_all_reservations(self):
        print("\n--- Testing Endpoint 1: GET /reservations (Retrieve All) ---")
        url = f"{self.base_url}/reservations"
        try:
            res = requests.get(url, timeout=5)
            passed = (res.status_code == 200)
            data = res.json() if res.headers.get("content-type") == "application/json" else res.text
            self.log_result("GET All Reservations", "GET", "/reservations", res.status_code, 200, passed, data)
        except requests.exceptions.RequestException as e:
            print(f"Connection Error: Unable to connect to partner API at {url}.")
            print("Please make sure your partner group's Flask app is running!")
            sys.exit(1)

    def test_get_reservation_by_id_success(self, res_id=1):
        print(f"\n--- Testing Endpoint 2: GET /reservations/{res_id} (Success Case) ---")
        url = f"{self.base_url}/reservations/{res_id}"
        res = requests.get(url)
        passed = (res.status_code == 200)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result(f"GET Reservation #{res_id}", "GET", f"/reservations/{res_id}", res.status_code, 200, passed, data)

    def test_get_reservation_by_id_error(self, invalid_id=9999):
        print(f"\n--- Testing Endpoint 2 (Error Handling): GET /reservations/{invalid_id} (404 Not Found) ---")
        url = f"{self.base_url}/reservations/{invalid_id}"
        res = requests.get(url)
        passed = (res.status_code == 404)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result("GET Reservation - 404 Error", "GET", f"/reservations/{invalid_id}", res.status_code, 404, passed, data)

    def test_post_reservation_success(self):
        print("\n--- Testing Endpoint 3: POST /reservations (Create Reservation - Success) ---")
        url = f"{self.base_url}/reservation"
        payload = {
            "requester_name": "Group 6 Tester",
            "comlab_name": "Lab 9",
            "reservation_date": "2026-11-28",
            "start_time": "14:00",
            "end_time": "16:00",
            "purpose": "DevNet API Consumer Testing"
        }
        res = requests.post(url, json=payload)
        passed = (res.status_code == 201)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        if passed and isinstance(data, dict) and "reservation" in data:
            self.new_reservation_id = data["reservation"].get("reservation_id")
        self.log_result("POST New Reservation", "POST", "/reservations", res.status_code, 201, passed, data)

    def test_post_reservation_error(self):
        print("\n--- Testing Endpoint 3 (Error Handling): POST /reservations (400 Bad Request) ---")
        url = f"{self.base_url}/reservations"
        # Invalid: end_time is earlier than start_time
        invalid_payload = {
            "requester_name": "Group 6 Tester",
            "comlab_name": "Lab 9",
            "reservation_date": "2026-11-28",
            "start_time": "16:00",
            "end_time": "14:00",
            "purpose": "Testing invalid time range"
        }
        res = requests.post(url, json=invalid_payload)
        passed = (res.status_code == 400)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result("POST Reservation - 400 Error", "POST", "/reservations", res.status_code, 400, passed, data)

    def test_put_reservation_success(self, default_id=1):
        target_id = self.new_reservation_id if self.new_reservation_id else default_id
        print(f"\n--- Testing Endpoint 4: PUT /reservations/{target_id} (Update - Success) ---")
        url = f"{self.base_url}/reservations/{target_id}"
        payload = {
            "status": "cancelled",
            "purpose": "Updated for testing cancellation"
        }
        res = requests.put(url, json=payload)
        passed = (res.status_code == 200)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result("PUT Update Reservation", "PUT", f"/reservations/{target_id}", res.status_code, 200, passed, data)

    def test_put_reservation_error_404(self, invalid_id=9999):
        print(f"\n--- Testing Endpoint 4 (Error Handling): PUT /reservations/{invalid_id} (404 Not Found) ---")
        url = f"{self.base_url}/reservations/{invalid_id}"
        payload = {"status": "cancelled"}
        res = requests.put(url, json=payload)
        passed = (res.status_code == 404)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result("PUT Reservation - 404 Error", "PUT", f"/reservations/{invalid_id}", res.status_code, 404, passed, data)

    def test_delete_active_reservation_error_400(self, active_id=2):
        print(f"\n--- Testing Endpoint 5 (Error Handling): DELETE /reservations/{active_id} (400 Active Reservation) ---")
        url = f"{self.base_url}/reservations/{active_id}"
        res = requests.delete(url)
        passed = (res.status_code == 400)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result("DELETE Active Reservation - 400 Error", "DELETE", f"/reservations/{active_id}", res.status_code, 400, passed, data)

    def test_delete_reservation_success(self):
        target_id = self.new_reservation_id if self.new_reservation_id else 1
        print(f"\n--- Testing Endpoint 5: DELETE /reservations/{target_id} (Success Case) ---")
        url = f"{self.base_url}/reservations/{target_id}"
        res = requests.delete(url)
        passed = (res.status_code == 200)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result("DELETE Non-Active Reservation", "DELETE", f"/reservations/{target_id}", res.status_code, 200, passed, data)

    def test_delete_reservation_error_404(self, invalid_id=9999):
        print(f"\n--- Testing Endpoint 5 (Error Handling): DELETE /reservations/{invalid_id} (404 Not Found) ---")
        url = f"{self.base_url}/reservations/{invalid_id}"
        res = requests.delete(url)
        passed = (res.status_code == 404)
        data = res.json() if res.headers.get("content-type") == "application/json" else res.text
        self.log_result("DELETE Reservation - 404 Error", "DELETE", f"/reservations/{invalid_id}", res.status_code, 404, passed, data)

    def print_summary_report(self):
        print("\n" + "=" * 80)
        print("                 PARTNER API CONSUMER TEST SUMMARY REPORT                   ")
        print("=" * 80)
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r["passed"])
        failed_tests = total_tests - passed_tests

        print(f"Target API Base URL    : {self.base_url}")
        print(f"Total Endpoints Tested : {total_tests}")
        print(f"Passed                 : {passed_tests}")
        print(f"Failed                 : {failed_tests}")
        print("-" * 80)
        print(f"{'Test Case':<34} | {'Method':<6} | {'Endpoint':<22} | {'Status':<6} | {'Result':<6}")
        print("-" * 80)

        for r in self.results:
            result_str = "PASS" if r["passed"] else "FAIL"
            status_display = f"{r['status_code']} ({r['expected_status']})"
            print(f"{r['test_name']:<34} | {r['method']:<6} | {r['endpoint']:<22} | {status_display:<6} | {result_str}")

        print("=" * 80)
        print("\nSUMMARY INFORMATION FOR GROUP DOCUMENTATION (SECTIONS 5 & 6):")
        print("• Endpoints Called:")
        print("   1. GET /reservations")
        print("   2. GET /reservations/<reservation_id>")
        print("   3. POST /reservations")
        print("   4. PUT /reservations/<reservation_id>")
        print("   5. DELETE /reservations/<reservation_id>")
        print("• Error Responses Handled:")
        print("   - GET /reservations/9999 -> 404 Not Found (Reservation not found)")
        print("   - POST /reservations (end_time <= start_time) -> 400 Bad Request (Invalid time range)")
        print("   - PUT /reservations/9999 -> 404 Not Found")
        print("   - DELETE /reservations/2 (status == 'reserved') -> 400 Bad Request (Active reservation)")
        print("   - DELETE /reservations/9999 -> 404 Not Found")
        print("=" * 80 + "\n")


def main():
    print(f"Starting API Consumer Test Suite against Partner API ({BASE_URL})...")
    tester = ReservationAPIConsumerTester(BASE_URL)

    # Execute Test Suite against Partner Endpoints
    tester.test_get_all_reservations()
    tester.test_get_reservation_by_id_success(1)
    tester.test_get_reservation_by_id_error(9999)
    tester.test_post_reservation_success()
    tester.test_post_reservation_error()
    tester.test_put_reservation_success(1)
    tester.test_put_reservation_error_404(9999)
    tester.test_delete_active_reservation_error_400(2)
    tester.test_delete_reservation_success()
    tester.test_delete_reservation_error_404(9999)

    # Output Summary Table
    tester.print_summary_report()


if __name__ == "__main__":
    main()
