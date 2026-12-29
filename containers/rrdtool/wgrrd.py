#!/usr/bin/env python3
import base64
import os
import subprocess
import sys
import time
import uuid

import requests

# Global variables
DEBUG = True
API_ADDRESS = "http://wireguard-webadmin:8000"

# Base directory for storing RRD files
RRD_DATA_PATH = "/rrd_data"
RRD_PEERS_PATH = os.path.join(RRD_DATA_PATH, "peers")
RRD_WGINSTANCES_PATH = os.path.join(RRD_DATA_PATH, "wginstances")

# Files of peers that no longer exist are deleted after this time without updates
DELETED_PEER_MAX_AGE = 30 * 86400
CLEANUP_INTERVAL = 86400


def debug_log(message):
    """
    Prints a debug message with a timestamp if DEBUG is enabled.
    Timestamp format is similar to syslog (e.g. "Mar 10 14:55:02").
    """
    if DEBUG:
        timestamp = time.strftime("%b %d %H:%M:%S")
        print(f"{timestamp} - DEBUG - {message}")


def get_api_key():
    """
    Reads the API key from a file and validates it as a UUID.
    Returns the API key as a string if valid, otherwise returns None.
    """
    api_key = None
    api_file_path = "/app_secrets/rrdtool_key"

    if os.path.exists(api_file_path) and os.path.isfile(api_file_path):
        with open(api_file_path, 'r') as file:
            key_content = file.read().strip()
            try:
                uuid_obj = uuid.UUID(key_content)
                if str(uuid_obj) == key_content:
                    api_key = str(uuid_obj)
            except Exception as e:
                debug_log(f"Error validating API key: {e}")
    return api_key


def create_peer_rrd(rrd_file):
    """
    Creates an RRD file for a peer with 3 data sources:
      - tx: COUNTER
      - rx: COUNTER
      - status: GAUGE
    """
    cmd = [
        "rrdtool", "create", rrd_file,
        "--step", "300",
        "DS:tx:DERIVE:600:0:U",
        "DS:rx:DERIVE:600:0:U",
        "DS:status:GAUGE:600:0:1",
        "RRA:AVERAGE:0.5:1:1440",
        "RRA:AVERAGE:0.5:6:700",
        "RRA:AVERAGE:0.5:24:775",
        "RRA:AVERAGE:0.5:288:797"
    ]
    try:
        subprocess.run(cmd, check=True)
        debug_log(f"Created peer RRD file: {rrd_file}")
    except subprocess.CalledProcessError as e:
        debug_log(f"Error creating peer RRD file: {rrd_file} {e}")


def create_instance_rrd(rrd_file):
    """
    Creates an RRD file for a wireguard instance with 2 data sources:
      - tx: COUNTER
      - rx: COUNTER
    """
    cmd = [
        "rrdtool", "create", rrd_file,
        "--step", "300",
        "DS:tx:DERIVE:600:0:U",
        "DS:rx:DERIVE:600:0:U",
        "RRA:AVERAGE:0.5:1:1440",
        "RRA:AVERAGE:0.5:6:700",
        "RRA:AVERAGE:0.5:24:775",
        "RRA:AVERAGE:0.5:288:797"
    ]
    try:
        subprocess.run(cmd, check=True)
        debug_log(f"Created instance RRD file: {rrd_file}")
    except subprocess.CalledProcessError as e:
        debug_log(f"Error creating instance RRD file: {rrd_file} {e}")


def fetch_peers(api_key):
    """
    Retrieves the UUID of every peer, indexed by interface and public key, because the RRD files are named after it.
    Returns None if the list is not available.
    """
    try:
        response = requests.get(f"{API_ADDRESS}/api/rrd_peers/", params={"rrdkey": api_key}, timeout=10)
        response.raise_for_status()
        peers = {}
        for peer in response.json()["peers"]:
            peers.setdefault((peer["interface"], peer["public_key"]), str(uuid.UUID(peer["uuid"])))
        return peers
    except requests.HTTPError as e:
        debug_log(f"Error fetching the peer list: status {e.response.status_code}")
    except Exception as e:
        # The message of a connection error contains the API key
        debug_log(f"Error fetching the peer list: {type(e).__name__}")
    return None


def prepare_peer_file(peer_uuid, public_key):
    """
    Returns the path of the RRD file of a peer, which may not exist yet. A file from the versions that used the public
    key as its name is renamed. Returns None if that fails: a new file in its place would hide the history.
    """
    rrd_file = os.path.join(RRD_PEERS_PATH, f"{peer_uuid}.rrd")
    if os.path.exists(rrd_file):
        return rrd_file
    old_name = base64.urlsafe_b64encode(public_key.encode()).decode().replace("=", "")
    old_file = os.path.join(RRD_PEERS_PATH, f"{old_name}.rrd")
    if os.path.exists(old_file):
        try:
            os.rename(old_file, rrd_file)
            debug_log(f"Renamed {old_file} to {rrd_file}")
        except OSError as e:
            debug_log(f"Error renaming {old_file} to {rrd_file}: {e}")
            return None
    return rrd_file


def prepare_peer_files(peers):
    """Peers without traffic are included, so the history of a suspended peer is renamed too."""
    for (interface, public_key), peer_uuid in peers.items():
        prepare_peer_file(peer_uuid, public_key)


def needs_peer_list(data, peers):
    """
    A new list is needed for an unknown public key, and before creating a file: it is also missing when the peer was
    deleted and the traffic data is older than that.
    """
    for interface, interface_peers in data.items():
        if not interface.startswith("wg"):
            continue
        for public_key in interface_peers:
            peer_uuid = peers.get((interface, public_key))
            if not peer_uuid or not os.path.exists(os.path.join(RRD_PEERS_PATH, f"{peer_uuid}.rrd")):
                return True
    return False


def delete_old_files(peers):
    """Deletes the files named after a UUID that is not in the list. It must have just been retrieved."""
    if not peers:
        return
    known_uuids = set(peers.values())
    for filename in os.listdir(RRD_PEERS_PATH):
        name, extension = os.path.splitext(filename)
        try:
            if extension != ".rrd" or str(uuid.UUID(name)) != name or name in known_uuids:
                continue
        except ValueError:
            continue
        rrd_file = os.path.join(RRD_PEERS_PATH, filename)
        try:
            if time.time() - os.path.getmtime(rrd_file) > DELETED_PEER_MAX_AGE:
                os.remove(rrd_file)
                debug_log(f"Deleted the RRD file of a peer that no longer exists: {rrd_file}")
        except OSError as e:
            debug_log(f"Error deleting {rrd_file}: {e}")


def process_peer(rrd_file, peer_data):
    """
    Processes a single peer:
      - Extracts the transfer data (tx and rx) from the peer data
      - Determines host status (1 for online, 0 for offline) based on the latest-handshakes value
      - Creates the RRD file if it does not exist
      - Executes the rrdtool command to update the RRD database with tx, rx, and status
    """
    # Create the RRD file if it doesn't exist
    if not os.path.exists(rrd_file):
        create_peer_rrd(rrd_file)

    # Extract transfer data (tx and rx)
    tx = peer_data.get("transfer", {}).get("tx", 0)
    rx = peer_data.get("transfer", {}).get("rx", 0)

    # Determine host status based on latest-handshakes.
    # Host is offline (0) if latest-handshakes is "0" or if more than 5 minutes (300s) have passed.
    latest_handshake = peer_data.get("latest-handshakes", "0")
    try:
        last_time = int(latest_handshake)
    except ValueError:
        last_time = 0

    current_time = int(time.time())
    status = 0 if (last_time == 0 or (current_time - last_time) > 300) else 1

    # Build the update command for rrdtool (syntax: "N:<tx>:<rx>:<status>")
    update_str = f"N:{tx}:{rx}:{status}"
    cmd = ["rrdtool", "update", rrd_file, update_str]

    debug_log("Executing peer update command: " + " ".join(cmd))

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        debug_log(f"Error updating peer RRD (file {rrd_file}): {e}")


def update_instance(interface, total_tx, total_rx):
    """
    Updates the RRD file for a wireguard instance corresponding to an interface.
    The file is stored in RRD_WGINSTANCES_PATH with the name <interface>.rrd.
    If the file does not exist, it will be created.
    The update command is: "N:<total_tx>:<total_rx>".
    """
    instance_file = os.path.join(RRD_WGINSTANCES_PATH, f"{interface}.rrd")

    # Create the instance RRD file if it doesn't exist
    if not os.path.exists(instance_file):
        create_instance_rrd(instance_file)

    update_str = f"N:{total_tx}:{total_rx}"
    cmd = ["rrdtool", "update", instance_file, update_str]

    debug_log("Executing instance update command: " + " ".join(cmd))

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        debug_log(f"Error updating RRD for instance {interface} (file {instance_file}): {e}")


def main_loop():
    """
    Main loop that:
      - Ensures the necessary directories exist
      - Retrieves the API key (terminating the script if invalid)
      - Waits for the list of peers, which is needed to name the files, and renames the files of older versions
      - Waits 30 seconds before the first query
      - Queries the wireguard status API every 5 minutes
      - Retrieves the list of peers again only when it is needed
      - Processes each peer using process_peer()
      - Aggregates total tx and rx per interface and updates the corresponding instance RRD
      - Deletes once a day the files of peers that no longer exist
      - Waits until 5 minutes have passed since the beginning of the loop before restarting
    """
    # Ensure directories exist
    os.makedirs(RRD_PEERS_PATH, exist_ok=True)
    os.makedirs(RRD_WGINSTANCES_PATH, exist_ok=True)

    # Retrieve API key before entering the loop; exit if invalid.
    api_key = get_api_key()
    if not api_key:
        print("API key not found or invalid. Exiting.")
        sys.exit(1)

    peers = fetch_peers(api_key)
    while peers is None:
        debug_log("Waiting for the peer list...")
        time.sleep(10)
        peers = fetch_peers(get_api_key())
    prepare_peer_files(peers)
    last_cleanup = 0

    debug_log("Waiting 30 seconds before first query...")
    time.sleep(30)

    while True:
        loop_start = time.time()
        # Refresh the API key on every iteration in case the file changes
        api_key = get_api_key()
        if not api_key:
            print("API key not found or invalid. Exiting.")
            sys.exit(1)

        # Build the URL for the API call
        url = f"{API_ADDRESS}/api/wireguard_status/?rrdkey={api_key}"
        debug_log("Querying API at: " + url)
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            debug_log("Error fetching or parsing API data: " + str(e))
            time.sleep(30)
            continue

        cleanup_due = loop_start - last_cleanup > CLEANUP_INTERVAL
        new_peers = fetch_peers(api_key) if cleanup_due or needs_peer_list(data, peers) else None
        if new_peers is not None:
            peers = new_peers
            if cleanup_due:
                delete_old_files(peers)
                last_cleanup = loop_start

        # Process each interface and its peers, aggregate tx and rx for the interface
        for interface, interface_peers in data.items():
            if not isinstance(interface, str) or not interface.startswith("wg"):
                if interface not in ['cache_information', 'status', 'message']:
                    debug_log(f"Skipping non-wg root key: {interface}")
                continue
            debug_log(f"Processing interface: {interface}")
            total_tx = 0
            total_rx = 0
            for peer_key, peer_info in interface_peers.items():
                peer_uuid = peers.get((interface, peer_key))
                rrd_file = prepare_peer_file(peer_uuid, peer_key) if peer_uuid else None
                if not rrd_file:
                    debug_log(f"Peer {peer_key} of {interface} was not recorded")
                elif new_peers is None and not os.path.exists(rrd_file):
                    debug_log(f"{rrd_file} was not created without an updated peer list")
                else:
                    process_peer(rrd_file, peer_info)
                # Sum the tx and rx values for this interface
                tx = peer_info.get("transfer", {}).get("tx", 0)
                rx = peer_info.get("transfer", {}).get("rx", 0)
                total_tx += tx
                total_rx += rx

            # Update the RRD for the wireguard instance with aggregated values
            update_instance(interface, total_tx, total_rx)

        # Calculate elapsed time and wait the remaining time to complete 5 minutes
        elapsed = time.time() - loop_start
        sleep_time = max(300 - elapsed, 0)
        debug_log(f"Waiting {sleep_time:.2f} seconds until next execution.")
        time.sleep(sleep_time)


if __name__ == '__main__':
    main_loop()
