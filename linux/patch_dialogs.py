"""Keep Electron 45's native dialog in sync with Daban Browser's embedded BrowserMCP."""

import hashlib
import json
from pathlib import Path
import shutil
import struct

DRIVER = "node_modules/@jackwener/browsermcp/dist/src/electron/driver.js"
DRIVER_SHA256 = "8cd4407d9e9cb0f21c391cf3140842cbcb346baa133ae312ddb2c07a882a3f7c"


def patch_driver(source):
    helper = Path(__file__).with_name("native_dialogs.js").read_text(encoding="utf-8")
    driver = "export class ElectronDriver {"
    attach = "        debuggerApi.on('detach', this.onDetach);"
    detach = "this.debuggerApi.removeListener('message', this.onMessage);"
    answer = "        await this.send('Page.handleJavaScriptDialog',"
    if any(source.count(text) != n for text, n in
           [(driver, 1), (attach, 1), (detach, 2), (answer, 1)]):
        raise ValueError("Unexpected BrowserMCP dialog implementation")
    source = source.replace(driver, helper + "\n" + driver)
    source = source.replace(attach, attach + "\n        this.nativeDialogs = trackNativeDialogs(this);")
    source = source.replace(detach, "this.nativeDialogs?.dispose(); " + detach)
    return source.replace(answer, """        const current = this.dialogInfo;
        await this.nativeDialogs?.close(current);
        if (this.dialogInfo !== current)
            throw new ActionError('stale_page', 'The JavaScript dialog changed');
""" + answer)


def packed_files(directory):
    for entry in directory["files"].values():
        if "files" in entry:
            yield from packed_files(entry)
        elif "offset" in entry:
            yield entry


def patch_dialogs(path):
    """Replace one pinned, single-block file, preserving all other ASAR payloads."""
    with path.open("rb") as archive:
        # ASAR starts with two Chromium Pickles, a size followed by a JSON string.
        tag, size, payload, length = struct.unpack("<4I", archive.read(16))
        if tag != 4 or size != payload + 4 or not 0 <= size - 8 - length <= 3:
            raise ValueError("Unexpected ASAR header")
        header = json.loads(archive.read(length))
        entry = header
        for part in DRIVER.split("/"):
            entry = entry["files"][part]
        start, original_size = int(entry["offset"]), entry["size"]
        archive.seek(8 + size + start)
        driver = archive.read(original_size)
        if hashlib.sha256(driver).hexdigest() != DRIVER_SHA256:
            raise ValueError("BrowserMCP changed. Review the Linux dialog patch.")
        patched = patch_driver(driver.decode()).encode()
        integrity = entry["integrity"]
        if integrity["algorithm"] != "SHA256" or len(patched) > integrity["blockSize"]:
            raise ValueError("Unexpected BrowserMCP integrity format")
        integrity["hash"] = hashlib.sha256(patched).hexdigest()
        integrity["blocks"] = [integrity["hash"]]
        entry["size"] = len(patched)
        for other in packed_files(header):
            offset = int(other["offset"])
            if offset >= start + original_size:
                other["offset"] = str(offset + len(patched) - original_size)

        data = json.dumps(header, ensure_ascii=False, separators=(",", ":")).encode()
        padding = bytes(-len(data) % 4)
        size_out = 8 + len(data) + len(padding)
        temp = path.with_suffix(".patched")
        with temp.open("xb") as out:
            out.write(struct.pack("<4I", 4, size_out, size_out - 4, len(data)))
            out.write(data + padding)
            archive.seek(8 + size)
            out.write(archive.read(start))
            out.write(patched)
            archive.seek(original_size, 1)
            shutil.copyfileobj(archive, out)
    temp.chmod(path.stat().st_mode)
    temp.replace(path)
