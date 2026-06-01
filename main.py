import json
import unittest
from datetime import datetime


def convertFromFormat1(jsonObject):
    """Convert data from Format 1 to unified format."""

    location_parts = jsonObject["location"].split("/")

    result = {
        "deviceID": jsonObject["deviceID"],
        "deviceType": jsonObject["deviceType"],
        "timestamp": jsonObject["timestamp"],
        "location": {
            "country": location_parts[0],
            "city": location_parts[1],
            "area": location_parts[2],
            "factory": location_parts[3],
            "section": location_parts[4]
        },
        "data": {
            "status": jsonObject["operationStatus"],
            "temperature": jsonObject["temp"]
        }
    }

    return result


def convertFromFormat2(jsonObject):
    """Convert data from Format 2 to unified format."""

    iso_timestamp = jsonObject["timestamp"]
    dt = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
    timestamp_ms = int(dt.timestamp() * 1000)

    result = {
        "deviceID": jsonObject["device"]["id"],
        "deviceType": jsonObject["device"]["type"],
        "timestamp": timestamp_ms,
        "location": {
            "country": jsonObject["country"],
            "city": jsonObject["city"],
            "area": jsonObject["area"],
            "factory": jsonObject["factory"],
            "section": jsonObject["section"]
        },
        "data": {
            "status": jsonObject["data"]["status"],
            "temperature": jsonObject["data"]["temperature"]
        }
    }

    return result


def main(jsonObject):
    """Detect format and call appropriate conversion function."""

    if "deviceID" in jsonObject and "operationStatus" in jsonObject:
        return convertFromFormat1(jsonObject)

    if "device" in jsonObject and "country" in jsonObject:
        return convertFromFormat2(jsonObject)

    raise ValueError("Unknown data format")


class TestTelemetryConverter(unittest.TestCase):

    def setUp(self):
        with open("data-1.json", "r", encoding="utf-8") as f:
            self.data1 = json.load(f)

        with open("data-2.json", "r", encoding="utf-8") as f:
            self.data2 = json.load(f)

        with open("data-result.json", "r", encoding="utf-8") as f:
            self.expected_result = json.load(f)

    def test_sanity(self):
        result1 = main(self.data1)

        self.assertIsNotNone(result1)
        self.assertIn("deviceID", result1)
        self.assertIn("deviceType", result1)
        self.assertIn("timestamp", result1)
        self.assertIn("location", result1)
        self.assertIn("data", result1)

    def test_dataType1(self):
        result = main(self.data1)
        self.assertEqual(result, self.expected_result)

    def test_dataType2(self):
        result = main(self.data2)
        self.assertEqual(result, self.expected_result)


if __name__ == "__main__":
    unittest.main()