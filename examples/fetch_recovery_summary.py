"""Fetch a privacy-conscious recovery summary with the Garmin Personal API client.

Health data is sensitive. Keep output local, do not commit exports, and review
fields before sharing. This example prints record counts and field names only;
it does not print the raw health records.
"""

# Copyright 2026 Garmin Ltd. or its subsidiaries.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from __future__ import annotations

import argparse
import json
from datetime import date, timedelta
from typing import Any

from garmin_personal_api import (
    GarminPersonalApiClient,
    PersonalApiAuthenticator,
    resolve_api_key,
)


def summarize(name: str, payload: Any) -> dict[str, Any]:
    """Return counts and field names without exposing record values."""
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict):
        records = [payload]
    else:
        records = []
    fields = sorted(
        {
            key
            for record in records
            if isinstance(record, dict)
            for key in record
        }
    )
    return {"dataset": name, "records": len(records), "fields": fields}


def main() -> None:
    today = date.today()
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--start-date",
        metavar="DATE",
        default=(today - timedelta(days=7)).isoformat(),
        help="Start date in YYYY-MM-DD format (default: seven days ago).",
    )
    parser.add_argument(
        "--end-date",
        metavar="DATE",
        default=today.isoformat(),
        help="End date in YYYY-MM-DD format (default: today).",
    )
    args = parser.parse_args()

    with PersonalApiAuthenticator() as authenticator:
        token = authenticator.obtain_token(resolve_api_key())
    with GarminPersonalApiClient(token.access_token) as client:
        summary = [
            summarize(
                "hrv_summaries",
                client.get_daily_hrv_summaries(args.start_date, args.end_date),
            ),
            summarize(
                "body_battery",
                client.get_daily_body_battery(args.start_date, args.end_date),
            ),
            summarize(
                "sleep_summaries",
                client.get_daily_sleep_summaries(args.start_date, args.end_date),
            ),
        ]
    print(
        json.dumps(
            {
                "start_date": args.start_date,
                "end_date": args.end_date,
                "datasets": summary,
                "privacy_note": (
                    "Counts and field names only. Review raw health data "
                    "locally before sharing any export."
                ),
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
