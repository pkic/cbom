"""Rebuild the synthetic example. No binaries, network access or test execution."""
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
DAY = "2026-12-28"
SERIAL = {
    "D1": "d71d3bce-8f6e-4656-af67-ffc607c82318",
    "D2": "11cecaee-1bbb-48fe-8e0e-79787fe9a178",
    "C1": "74c61425-7bb0-45a7-8c08-04d248f7f3de",
    "C2": "f68fe6ab-51cf-4661-8fd7-e525ea0b652e",
    "S1": "bd5e3bb6-afe3-4ce9-ae34-fdf2ee52c3db",
    "S2": "ae551d87-0687-4f05-beb7-24764e35e472",
}
NAMES = {"D": "keccak.o", "C": "client", "S": "service"}
CHECKS = ["key generation", "encapsulation", "decapsulation", "key checks"]
PROVENANCE = "evidence/build-provenance.json"
REPORT = "evidence/test-report.json"
FILES = {}


def digest(data):
    return sha256(data).hexdigest()


def save(name, data):
    FILES[name] = (json.dumps(data, indent=2) + "\n").encode()


def link(record):
    return f"urn:cdx:{SERIAL[record]}/1"


def path(record):
    return f"examples/cbom-{NAMES[record[0]].split('.')[0]}-{record.lower()}.cdx.json"


def artifact(label):
    # Each synthetic object is a single ASCII line, including its final LF.
    text = f"keccak.o K{label[1]}\n"
    if label[0] != "K":
        text = f"{NAMES[label[0]]} {label} linked with " + text
    return {"id": label, "sha256": digest(text.encode("ascii"))}


def hashes(value):
    return [{"alg": "SHA-256", "content": value}]


def prop(key, value):
    return {"name": "pkic:profile:" + key, "value": value}


def reference(kind, target, url, context=None):
    ref = {"type": kind, "url": url, "comment": target,
           "hashes": hashes(digest(FILES[target]))}
    if context:
        ref["properties"] = [prop("context", context)]
    return ref


def record(key, time):
    role, generation = key
    obj = role == "D"
    name = NAMES[role]
    label = "K" + generation if obj else key
    subject = {
        "type": "file" if obj else "application", "bom-ref": name,
        "name": name, "version": label,
        "hashes": hashes(artifact(label)["sha256"]),
        "properties": [prop("subjectType", "product"), prop("coverage", "partial")],
        "parties": [{"bom-ref": "author", "roles": [{"role": "author"}],
                     "organization": {"name": "Example Lab (synthetic)"}}],
        "identifiers": [{"party": "author", "identities": [
            {"scheme": "purl", "value": f"pkg:generic/example/{name}@{label}"}]}],
    }
    algorithm = {"primitive": "other"} if obj else {
        "primitive": "kem", "algorithmFamily": "ML-KEM", "parameterSetIdentifier": "768"}
    components = [{
        "type": "cryptographic-asset", "bom-ref": "algorithm",
        "name": "Keccak-f[1600]" if obj else "ML-KEM-768",
        "cryptoProperties": {"assetType": "algorithm", "algorithmProperties": algorithm},
    }]
    bom = {
        "specFormat": "CycloneDX", "specVersion": "2.0",
        "$comment": "Synthetic draft. Partial inventory for a linked-object example.",
        "serialNumber": "urn:uuid:" + SERIAL[key], "version": 1,
        "metadata": {"timestamp": DAY + "T" + time + ":00Z", "lifecycles": [{"phase": "build"}]},
        "inventories": [{"bom-ref": "inventory", "subject": subject, "components": components}],
        "dependencies": [{"ref": name, "provides": ["algorithm"]}],
    }
    if not obj:
        dep = "D" + generation
        obj_file = json.loads(FILES[path(dep)])["inventories"][0]["subject"]
        # The edge uses a local ID. The BOM-Link identifies the object in its own CBOM.
        local = {k: obj_file[k] for k in ("type", "bom-ref", "name", "version", "hashes")}
        target = link(dep) + "#" + obj_file["bom-ref"]
        local["externalReferences"] = [reference("bom", path(dep), target)]
        components.append(local)
        bom["dependencies"][0]["dependsOn"] = [local["bom-ref"]]
        # This synthetic interface provides a scope control. T1 does not test TLS.
        components.append({
            "type": "service", "bom-ref": "tls", "name": "Example TLS interface",
            "properties": [prop("interfaceType", "interconnect" if role == "C" else "service"),
                           prop("protocol", "TLS"), prop("protocolVersion", "1.3")],
        })
        refs = [reference("bom", path(dep), link(dep), "cited-document")]
        if generation == "1":
            url = "https://example.org/shared-keccak-relink/"
            refs += [reference("attestation", PROVENANCE, url + PROVENANCE, "build-provenance"),
                     reference("test-report", REPORT, url + REPORT)]
        bom["externalReferences"] = refs
    save(path(key), bom)


def build():
    record("D1", "08:00")
    save(PROVENANCE, {
        "id": "B1", "synthetic": True, "issued": DAY + "T08:20:00Z",
        "action": "Static link of the same object into two executables",
        "input": artifact("K1"), "inputRecord": link("D1"),
        "inputRecordSHA256": digest(FILES[path("D1")]),
        "outputs": [artifact("C1"), artifact("S1")],
    })
    save(REPORT, {
        "id": "T1", "synthetic": True, "issued": DAY + "T08:40:00Z",
        "scope": "ML-KEM-768 functional checks on each named executable only",
        "build": "B1", "buildProvenanceSHA256": digest(FILES[PROVENANCE]),
        "runs": [{"id": "T1-" + key, "executable": artifact(key),
                  "checks": {test: "pass" for test in CHECKS}} for key in ("C1", "S1")],
        "excluded": ["service rebuild", "protocol negotiation", "source-only findings"],
    })
    record("C1", "09:00")
    record("S1", "09:00")
    record("D2", "10:00")
    record("C2", "11:00")
    record("S2", "11:00")
    save("verdict.json", {
        "id": "V1", "synthetic": True, "issued": DAY + "T11:30:00Z",
        "policy": {"rule": "README.md#applicability-v1",
                   "documentSHA256": digest((ROOT / "README.md").read_bytes())},
        "records": {key: {"bomLink": link(key), "path": path(key),
                          "sha256": digest(FILES[path(key)])}
                    for key in ("D1", "C1", "S1", "D2", "C2", "S2")},
        "evidence": {key: {"path": name, "sha256": digest(FILES[name])}
                     for key, name in (("B1", PROVENANCE), ("T1", REPORT))},
        "scope": {"functionalPerProduct": CHECKS, "serviceOnly": "independent rebuild receipt"},
        "stillApplies": {"linked": ["C1", "S1", "D1"], "client": "4/4", "service": "4/5",
                         "basis": "B1 identifies K1 in both outputs. T1 covers those outputs. No rebuild receipt."},
        "planAtStaging": {"at": DAY + "T10:00:00Z", "target": "K2", "dependency": "D2",
                          "unchanged": ["C1", "S1", "D1"], "client": "0/4", "service": "0/5",
                          "basis": "K2 was staged. Neither executable contained it."},
        "afterRelink": {"linked": ["C2", "S2", "D2"], "client": "0/4", "service": "0/5",
                        "basis": "Both executable digests changed. B1 and T1 cover neither.",
                        "needed": "Bind the K2 link to both new outputs, repeat four checks on each and obtain the service rebuild receipt."},
        "decision": "Hold the planned K2 release pending fresh evidence."
    })


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit("usage: python3 build.py [--check]")
    build()
    for name, data in FILES.items():
        dest = ROOT / name
        if "--check" in sys.argv:
            if not dest.is_file() or dest.read_bytes() != data:
                sys.exit(f"Missing or changed file: {name}")
        else:
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(data)
    print(f"{len(FILES)} synthetic files " + ("checked" if sys.argv[1:] else "written"))
