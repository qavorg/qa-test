"""Generate the two labeled, finite-file workloads."""

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path


START = datetime(2024, 6, 8, 8, tzinfo=timezone.utc)
LOGIN_SOURCE = "198.51.100.40"
ADMIN_SOURCE = "203.0.113.82"


def records(row, rows_per_file):
    clock = (START + timedelta(seconds=row - 1)).strftime("%H:%M:%S")
    client = f"192.0.2.{1 + (row - 1) % 32}"
    web_client = client
    request = 'GET /catalog HTTP/1.1'
    response = "200 720"
    auth = f"Accepted publickey for sync from {client} port 42310 ssh2"

    if 51 <= row <= 54:
        web_client = LOGIN_SOURCE
        request = "POST /login HTTP/1.1"
        response = "401 42"
        auth = f"Failed password for records from {LOGIN_SOURCE} port 41420 ssh2"
    elif rows_per_file - 3 <= row <= rows_per_file - 1:
        web_client = ADMIN_SOURCE
        request = "GET /admin HTTP/1.1"
        response = "403 88"

    web = f'{web_client} - - [08/Jun/2024:{clock} +0000] "{request}" {response}'
    ssh = f"Jun  8 {clock} qa-node sshd[2450]: {auth}"
    return web, ssh


def materialize(output_directory):
    for total in (1000, 10000):
        destination = output_directory / str(total)
        destination.mkdir(parents=True, exist_ok=True)
        rows_per_file = total // 2
        with (destination / "webserver.log").open("wb") as web:
            with (destination / "auth.log").open("wb") as ssh:
                for row in range(1, rows_per_file + 1):
                    web_record, auth_record = records(row, rows_per_file)
                    web.write((web_record + "\n").encode("ascii"))
                    ssh.write((auth_record + "\n").encode("ascii"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path)
    materialize(parser.parse_args().output_directory)
