"""Copy encrypted WhatsApp files from one authorised phone to the owner's Nextcloud."""
import argparse
import datetime
import hashlib
import io
import json
import pathlib
import re
import shlex
import subprocess
import zipfile

ROOT = "/sdcard/Android/media/com.whatsapp/WhatsApp"
LIMIT = 128 * 1024 * 1024


def valid(name):
    return bool(re.fullmatch(r"(Databases|Backups)/([A-Za-z0-9_+=-]+/)*[A-Za-z0-9_+=-][A-Za-z0-9_.+=-]*\.crypt[0-9]+", name))


def collect(shell):
    def inventory():
        paths = shell("find Databases Backups -type f").decode().splitlines()
        if not paths or not all(map(valid, paths)) or len(paths) != len(set(paths)):
            raise ValueError("Unexpected folder contents. Review locally before copying.")
        if not any(re.fullmatch(r"Databases/msgstore\.db\.crypt[0-9]+", p) for p in paths):
            raise ValueError("Missing base database")
        return sorted(paths)

    paths = inventory()
    def read(path):
        size = int(shell("stat -c %s " + path))
        if not 0 < size <= LIMIT:
            raise ValueError("Unsupported size")
        data = shell("cat " + path)
        if len(data) != size:
            raise ValueError("Incomplete read")
        return data

    files = {}
    total = 0
    for path in paths:
        data = read(path)
        total += len(data)
        if total > LIMIT:
            raise ValueError("Snapshot exceeds 128 MiB")
        files[path] = data
    if paths != inventory() or any(read(p) != files[p] for p in paths):
        raise ValueError("Files changed during read. Retry after WhatsApp finishes.")
    return files


def archive(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for path, data in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(path), data)
    return buf.getvalue()


def verify(blob, returned, files):
    if blob != returned:
        raise ValueError("Remote bytes differ")
    with zipfile.ZipFile(io.BytesIO(returned)) as z:
        if sorted(z.namelist()) != sorted(files) or any(z.read(p) != v for p,v in files.items()):
            raise ValueError("Archive verification failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ["serial", "model", "host", "container", "user"]:
        parser.add_argument("--" + option, required=True)
    parser.add_argument("--create-folder", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.@-]*", args.user) or args.host.startswith("-"):
        parser.error("Check account or SSH host")
    adb = ["adb", "-s", args.serial, "exec-out"]
    if subprocess.check_output(adb + ["getprop", "ro.product.model"]).decode().strip() != args.model:
        raise RuntimeError("Wrong phone")
    if subprocess.check_output(adb + ["am", "get-current-user"]).strip() != b"0":
        raise RuntimeError("Expected primary profile")

    def shell(command):
        return subprocess.check_output(adb + ["cd " + ROOT + " && " + command], timeout=120)

    def occ(*cmd, data=b""):
        remote = ["sudo", "docker", "exec", "-i", "-u", "www-data", args.container, "php", "occ", *cmd]
        return subprocess.check_output(["ssh", "-oBatchMode=yes", "-oStrictHostKeyChecking=yes",
            "-oUserKnownHostsFile=" + str(pathlib.Path.home()/".ssh"/"known_hosts"),
            args.host, shlex.join(remote)], input=data, timeout=240)

    files = collect(shell)
    blob = archive(files)
    stamp = datetime.date.today().isoformat()
    folder = "/" + args.user + "/files/WhatsApp Backups"
    filename = "WhatsApp-" + stamp + "-" + hashlib.sha256(blob).hexdigest()[:16] + ".zip"
    target = folder + "/" + filename
    if args.create_folder:
        occ("files:mkdir", folder)
    listing = json.loads(occ("files:list", "--output=json", folder))
    # Reuse an identical snapshot even when the phone reconnects on another day.
    same = [item["name"] for item in listing
            if re.fullmatch(r"WhatsApp-\d{4}-\d{2}-\d{2}-[a-f0-9]{16}\.zip", item["name"])
            and item["name"][-20:] == filename[-20:]]
    if same:
        filename = max(same)
        target = folder + "/" + filename
    else:
        occ("files:put", "-", target, data=blob)
    verify(blob, occ("files:get", target), files)
    print("Verified", len(files), "files,", sum(map(len, files.values())), "source bytes,", filename)


if __name__ == "__main__":
    main()
