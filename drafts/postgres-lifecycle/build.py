#!/usr/bin/env python3
"""Draft example: PostgreSQL 18.7 at three lifecycle stages, with measured deployment values.

Writes one product record (implemented) with its SBOM, and for each of two configurations of the
same lab server a configured and an observed record. The product record is written from the public
source at tag REL_18_7. The deployment records take their values from the files in evidence/,
which lab/run_lab.sh wrote from a real server: change the evidence and the records change.

Usage: python3 drafts/postgres-lifecycle/build.py
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, EV = os.path.join(HERE, "examples"), os.path.join(HERE, "evidence")
P = "pkic:profile:"
STAMP = "2026-12-24T13:00:00Z"
REPO = "https://github.com/pkic/cbom/blob/main/drafts/postgres-lifecycle/"
AUTHOR = {"name": "PKI Consortium CBOM Profiles Working Group (worked example)",
          "url": [{"name": "website", "url": "https://pkic.org"}]}
PG = "pkg:github/postgres/postgres@REL_18_7"
SSL = "pkg:generic/openssl@3.5.9"
SRC = "https://github.com/postgres/postgres/blob/REL_18_7/"
DOC = "https://www.postgresql.org/docs/18/"
ID = "90571835-0000-4000-8000-"
SERIAL = {"product": ID + "000000000001", "sbom": ID + "0000000000b0",
          "tls-default": (ID + "c00000000001", ID + "0b0000000001"),
          "tls-hybrid": (ID + "c00000000002", ID + "0b0000000002")}
PRODUCT, SBOM = "cbom-postgresql-18.7-product.cdx.json", "postgresql-18.7-sbom.cdx.json"
HYBRID = "ssl_groups = 'X25519MLKEM768:X25519:prime256v1'"
# The TLS groups and signature schemes of an OpenSSL 3.5.9 default build. The lab negotiated
# X25519MLKEM768, x25519 and secp256r1, and signed with ecdsa_secp256r1_sha256 and mldsa65.
GROUPS = ["X25519MLKEM768", "SecP256r1MLKEM768", "SecP384r1MLKEM1024", "MLKEM512", "MLKEM768", "MLKEM1024",
          "x25519", "secp256r1", "secp384r1", "secp521r1", "x448", "ffdhe2048", "ffdhe3072", "ffdhe4096",
          "ffdhe6144", "ffdhe8192"]
SIGS = ["ecdsa_secp256r1_sha256", "ecdsa_secp384r1_sha384", "ecdsa_secp521r1_sha512", "ed25519",
        "rsa_pss_rsae_sha256", "rsa_pss_rsae_sha384", "rsa_pss_rsae_sha512", "mldsa44", "mldsa65", "mldsa87"]
CIPHER = {"TLS_AES_256_GCM_SHA384": "AES-256-GCM", "TLS_AES_128_GCM_SHA256": "AES-128-GCM",
          "TLS_CHACHA20_POLY1305_SHA256": "ChaCha20-Poly1305",
          "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384": "AES-256-GCM"}
GROUP = {"X25519MLKEM768": "X25519MLKEM768", "X25519": "x25519", "prime256v1": "secp256r1"}


# ------------------------------------------------------------------ helpers ---
def write(name, obj):
    data = (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    with open(os.path.join(OUT, name), "wb") as fh:
        fh.write(data)


def digest(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def props(pairs):
    return [{"name": P + k, "value": one} for k, v in pairs for one in (v if isinstance(v, list) else [v])]


def ident(value, scheme="purl"):
    return [{"party": "party:document-author", "identities": [{"scheme": scheme, "value": value}]}]


def ref(kind, url, context, comment, protocol=None, sha=None):
    r = {"type": kind, "url": url, "comment": comment,
         "properties": props([("context", context)] + ([("accessProtocol", protocol)] if protocol else []))}
    if sha:
        r["hashes"] = [{"alg": "SHA-256", "content": sha}]
    return r


def guide(page, comment):
    return [ref("documentation", DOC + page, "configuration-guidance", comment, "web-page")]


def iface(bom_ref, name, kind, pairs, refs=None):
    c = {"type": "service", "bom-ref": bom_ref, "name": name,
         "properties": props([("interfaceType", kind)] + pairs)}
    if refs:
        c["externalReferences"] = refs
    return c


def purposes(**status):
    """One capability entry for each purpose. A status is 'available' or (status, blocker)."""
    out = []
    for name, s in status.items():
        pre = "capabilityByPurpose:%s:" % name.replace("_", "-")
        if s == "available":
            out += [(pre + "capabilityStatus", s), (pre + "validatedModeAvailability", "no-validated-mode")]
        else:
            out += [(pre + "capabilityStatus", s[0]), (pre + "blockedBy", s[1])]
    return out


def openssl():
    return {"type": "library", "bom-ref": "lib:openssl", "name": "OpenSSL", "version": "3.5.9",
            "identifiers": ident(SSL)}


def document(serial, comment, stamp, phase, subject, comps, deps, refs, aggregate="complete"):
    return {"specFormat": "CycloneDX", "specVersion": "2.0", "$comment": comment,
            "serialNumber": "urn:uuid:" + serial, "version": 1,
            "metadata": {"timestamp": stamp, "lifecycles": [{"phase": phase}],
                         "supplier": {"name": AUTHOR["name"], "url": ["https://pkic.org"]}},
            "inventories": [{"bom-ref": "inventory:subject", "subject": subject, "components": comps}],
            "dependencies": deps,
            "compositions": [{"kind": "components", "aggregate": aggregate, "targets": ["inventory:subject"]}],
            "externalReferences": refs}


# ------------------------------------------------------- the product record ---
NOT_PLANNED = ("not-planned", "product")
BASE = [("executionEnvironment", "software"), ("moduleValidationScheme", "none"),
        ("certificationImpact", "not-applicable")]
# TLS: every algorithm comes from OpenSSL. The signing and key-protection purposes do not arise in TLS.
TLS_CAPABLE = purposes(key_establishment="available", encryption="available", entity_authentication="available",
                       data_integrity="available", key_derivation="available", non_repudiation=NOT_PLANNED,
                       key_protection=NOT_PLANNED)
# SCRAM uses HMAC-SHA-256 and a password only, so it has nothing that Shor's algorithm breaks.
SCRAM = purposes(key_establishment=NOT_PLANNED, encryption=NOT_PLANNED, entity_authentication="available",
                 data_integrity="available", key_derivation="available", non_repudiation=NOT_PLANNED,
                 key_protection=NOT_PLANNED)
NOTHING = purposes(key_establishment=NOT_PLANNED, encryption=NOT_PLANNED, entity_authentication=NOT_PLANNED,
                   data_integrity=NOT_PLANNED, key_derivation=NOT_PLANNED, non_repudiation=NOT_PLANNED,
                   key_protection=NOT_PLANNED)


def scram_facts():
    return [("protocol", "PostgreSQL"), ("protocolVersion", "3.2"),
            ("keyExchange", "none"), ("encryption", "none"), ("authentication", "SCRAM-SHA-256"),
            ("implementingLibrary", PG), ("protocolVersionsSupported", ["3.0", "3.2"]),
            ("keyExchangeSupported", "none"), ("authenticationSupported", ["SCRAM-SHA-256", "MD5"]),
            ("enablementMethod", "already-enabled"), ("transitionMode", "side-by-side"),
            ("keysStoredIn", "sto-data"), ("trustServiceDependencies", "random-bit-generator")] + BASE + SCRAM


def product_interfaces():
    return [
        iface("svc-tls", "TLS on the server port (5432)", "service", [
            ("protocol", "TLS"), ("protocolVersion", "1.3"),
            ("endpointRole:client", "endpoint:database-client"), ("endpointRole:server", "endpoint:postgres"),
            ("keyExchange", "x25519"), ("encryption", "AES-256-GCM"), ("authentication", "deployment-defined"),
            ("protocolVersionsSupported", ["1.2", "1.3"]), ("keyExchangeSupported", GROUPS),
            ("authenticationSupported", SIGS),
            ("algorithmSelection", "ssl_groups, ssl_tls13_ciphers, ssl_ciphers, ssl_min_protocol_version and "
                                   "ssl_max_protocol_version in postgresql.conf. The key type follows from the "
                                   "certificate in ssl_cert_file."),
            ("enablementMethod", "configuration"), ("enablementSetting", HYBRID), ("transitionMode", "side-by-side"),
            ("integrationConstraints", "The default is ssl_groups = 'X25519:prime256v1'. PostgreSQL always passes this "
                                       "list to OpenSSL, so the hybrid default of OpenSSL 3.5 does not apply."),
            ("integrationConstraints", "The hybrid group needs TLS 1.3. The default minimum is TLS 1.2, so a TLS 1.2 "
                                       "client still negotiates a classical group."),
            ("integrationConstraints", "With an ML-DSA certificate, the psql and libpq of this release cannot log in with "
                                       "a SCRAM password unless the client sets channel_binding=disable. RFC 5929 does "
                                       "not say which hash to use for such a certificate. Known to the project since "
                                       "October 2025."),
            ("integrationConstraints", "No server view or log line reports the negotiated group."),
            ("keysStoredIn", "sto-serverkey"),
            ("trustServiceDependencies", ["certificate-authority", "random-bit-generator"]),
            ("terminatedBy", "workload")] + BASE + TLS_CAPABLE + [("defaultState", "disabled")],
            guide("ssl-tcp.html", "Where the operator switches TLS on and supplies the server certificate and key.")),
        iface("svc-plain", "PostgreSQL protocol without TLS on the server port (5432)", "service", [
            ("protocol", "PostgreSQL"), ("protocolVersion", "3.2"),
            ("endpointRole:client", "endpoint:database-client"), ("endpointRole:server", "endpoint:postgres"),
            ("keyExchange", "none"), ("encryption", "none"), ("authentication", "none"),
            ("implementingLibrary", PG), ("protocolVersionsSupported", ["3.0", "3.2"]),
            ("keyExchangeSupported", "none"), ("authenticationSupported", "none"),
            ("algorithmSelection", "Refused when every TCP entry in pg_hba.conf is of type hostssl."),
            ("integrationConstraints", "By default the server listens on localhost only (listen_addresses)."),
            ("enablementMethod", "not-available"), ("transitionMode", "side-by-side"),
            ("keysStoredIn", "none"), ("trustServiceDependencies", "none"), ("terminatedBy", "none")]
            + BASE + NOTHING + [("defaultState", "enabled")]),
        iface("svc-login", "Password login of database users (SCRAM)", "service", [
            ("endpointRole:client", "endpoint:database-client"), ("endpointRole:server", "endpoint:postgres"),
            ("algorithmSelection", "The method of each pg_hba.conf entry, and password_encryption for new passwords."),
            ("integrationConstraints", "Carried over svc-tls or svc-plain. Over TLS it is bound to the server certificate."),
            ("integrationConstraints", "Unless initdb is told otherwise, it sets the method for local connections to "
                                       "'trust', which asks for no password."),
            ("integrationConstraints", "MD5 password verifiers are still accepted and are deprecated."),
            ("integrationConstraints", "Two other methods are not separate interfaces: client certificates are part of "
                                       "svc-tls, and OAuth needs a validator module that PostgreSQL does not supply.")]
            + scram_facts() + [("defaultState", "disabled")]),
        iface("mgmt-sql", "Administration over SQL by a superuser", "management", [
            ("endpointRole:administrator", "endpoint:database-client"), ("endpointRole:server", "endpoint:postgres"),
            ("algorithmSelection", "The method of each pg_hba.conf entry, and password_encryption for new passwords."),
            ("integrationConstraints", "ALTER SYSTEM with pg_reload_conf() changes the TLS settings of the running server, "
                                       "ssl_groups included. allow_alter_system = off stops that command, but the "
                                       "documentation says that it is not a security feature."),
            ("integrationConstraints", "Carried over svc-tls or svc-plain, on the same port as other database users."),
            ("managesKeys", "no")]
            + scram_facts() + [("defaultState", "enabled")]),
        iface("int-replication", "Connection of a standby server to its primary", "peer", [
            ("protocol", "TLS"), ("protocolVersion", "1.3"),
            ("endpointRole:standby", "endpoint:postgres"), ("endpointRole:primary", "endpoint:primary-server"),
            ("keyExchange", "peer-defined"), ("encryption", "peer-defined"), ("authentication", "peer-defined"),
            ("protocolVersionsSupported", ["1.2", "1.3"]), ("keyExchangeSupported", GROUPS),
            ("authenticationSupported", SIGS),
            ("algorithmSelection", "primary_conninfo. libpq has no setting for the groups: it offers the OpenSSL "
                                   "defaults, X25519MLKEM768 first, and the primary's ssl_groups decides."),
            ("enablementMethod", "already-enabled"), ("transitionMode", "side-by-side"),
            ("integrationConstraints", "sslmode defaults to 'prefer': the connection falls back to plaintext if the primary "
                                       "has no TLS, and the certificate is not verified."),
            ("integrationConstraints", "Logical replication subscriptions connect in the same way."),
            ("keysStoredIn", "out-of-band"),
            ("trustServiceDependencies", ["certificate-authority", "random-bit-generator"]),
            ("terminatedBy", "workload")] + BASE + TLS_CAPABLE + [("defaultState", "disabled")]),
        iface("int-radius", "Password check against a RADIUS server", "interconnect", [
            ("protocol", "other"), ("protocolVersion", "RFC 2865"),
            ("endpointRole:client", "endpoint:postgres"), ("endpointRole:server", "endpoint:radius-server"),
            ("keyExchange", "none"), ("encryption", "MD5 keystream (RFC 2865, 5.2)"),
            ("authentication", "MD5 with a shared secret (RFC 2865, 3)"),
            ("implementingLibrary", PG), ("protocolVersionsSupported", "RFC 2865"),
            ("keyExchangeSupported", "none"), ("authenticationSupported", "MD5 with a shared secret (RFC 2865, 3)"),
            ("algorithmSelection", "None. The algorithm is fixed; radiussecrets in pg_hba.conf holds the shared secret."),
            ("integrationConstraints", "UDP, not TLS. Only the password is hidden; the user name is sent in clear."),
            ("enablementMethod", "not-available"), ("transitionMode", "unknown"),
            ("keysStoredIn", "out-of-band"), ("trustServiceDependencies", "random-bit-generator"),
            ("terminatedBy", "workload")] + BASE + NOTHING + [("defaultState", "disabled")]),
        iface("sto-serverkey", "Private key of the server certificate (ssl_key_file)", "storage", [
            ("encryption", "deployment-defined"), ("keyWrapping", "none"), ("keyWrappingSupported", "none"),
            ("implementingLibrary", SSL),
            ("algorithmSelection", "The operator chooses the format of the key file. ssl_passphrase_command supplies the "
                                   "passphrase of an encrypted one."),
            ("integrationConstraints", "The server refuses a key file that other users can read."),
            ("enablementMethod", "not-available"), ("transitionMode", "unknown"),
            ("keysStoredIn", "out-of-band"), ("trustServiceDependencies", "none")]
            + BASE + NOTHING + [("defaultState", "disabled")],
            guide("runtime-config-connection.html", "ssl_key_file and ssl_passphrase_command.")),
        iface("sto-data", "Data directory: tables, write-ahead log and password verifiers", "storage", [
            ("encryption", "none"), ("keyWrapping", "none"), ("keyWrappingSupported", "none"),
            ("implementingLibrary", PG),
            ("algorithmSelection", "Not applicable: the server has no encryption of data at rest."),
            ("integrationConstraints", "Encryption at rest has to come from the file system or the disk. Page checksums "
                                       "are on by default and detect faults, not changes made on purpose."),
            ("integrationConstraints", "pg_authid holds SCRAM-SHA-256 verifiers with 4096 iterations, not passwords."),
            ("enablementMethod", "not-available"), ("transitionMode", "unknown"),
            ("keysStoredIn", "none"), ("trustServiceDependencies", "none")]
            + BASE + NOTHING + [("defaultState", "enabled")]),
    ]


def product_subject(pairs):
    return {"type": "application", "bom-ref": "app:postgresql", "name": "PostgreSQL", "version": "18.7",
            "licenses": [{"license": {"id": "PostgreSQL"}}],
            "description": "The PostgreSQL server built from the source release with OpenSSL 3.5.9. The build has no GSSAPI, "
                           "LDAP or PAM support, and the extensions in contrib are not included. Described by the "
                           "working group from the public source, not by the PostgreSQL project.",
            "properties": props(pairs), "identifiers": ident(PG),
            "parties": [{"bom-ref": "party:document-author", "roles": [{"role": "author"}], "organization": AUTHOR},
                        {"bom-ref": "party:supplier", "roles": [{"role": "supplier"}],
                         "organization": {"name": "PostgreSQL Global Development Group",
                                          "url": [{"name": "website", "url": "https://www.postgresql.org"}]}}]}


def product():
    comps = [openssl()] + product_interfaces()
    names = [c["bom-ref"] for c in comps[1:]]
    return document(
        SERIAL["product"],
        "DRAFT EXAMPLE CBOM, lifecycle stage 'implemented'. PostgreSQL 18.7 built with OpenSSL 3.5.9. Real values from the "
        "public source at tag REL_18_7, partly confirmed on a lab server. Not reviewed by the PostgreSQL project. The product "
        "can use the hybrid group X25519MLKEM768, and its default configuration does not permit it.",
        STAMP, "build",
        product_subject([("subjectType", "product"), ("coverage", "all"), ("productCertificationScheme", "none"),
                         ("absent:vulnerability-statements", "not-published"), ("absent:roadmap", "not-published")]),
        comps,
        [{"ref": "app:postgresql", "dependsOn": ["lib:openssl"] + names},
         {"ref": "lib:openssl", "provides": ["svc-tls", "int-replication"]},
         {"ref": "svc-tls", "dependsOn": ["sto-serverkey"]}, {"ref": "svc-login", "dependsOn": ["sto-data"]},
         {"ref": "mgmt-sql", "dependsOn": ["sto-data"]}],
        [ref("bom", "urn:cdx:%s/1" % SERIAL["sbom"], "sbom", "Companion SBOM: examples/" + SBOM + ".",
             sha=digest(os.path.join(OUT, SBOM))),
         ref("advisories", "https://www.postgresql.org/support/security/", "advisories",
             "Security advisories of the PostgreSQL project.", "web-page"),
         ref("security-contact", "https://www.postgresql.org/support/security/", "security-contact",
             "How to report a security problem.", "web-page"),
         ref("documentation", "https://www.postgresql.org/support/versioning/", "support-lifecycle",
             "Supported versions and the date of the last release of each.", "web-page")])


def sbom():
    return document(SERIAL["sbom"], "DRAFT EXAMPLE SBOM for PostgreSQL 18.7 built with OpenSSL 3.5.9. Lists only the library "
                    "that the CBOM names, so its composition is incomplete.", STAMP, "build", product_subject([]),
                    [openssl()], [{"ref": "app:postgresql", "dependsOn": ["lib:openssl"]}], [], "incomplete")


# ---------------------------------------------------- the deployment records ---
TITLE = {"tls-default": "TLS switched on, every other TLS setting at its default",
         "tls-hybrid": "TLS switched on, and the hybrid group added to ssl_groups"}


def evidence(name):
    with open(os.path.join(EV, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def cite(name, comment):
    with open(os.path.join(OUT, name), encoding="utf-8") as fh:
        serial = json.load(fh)["serialNumber"][9:]
    return ref("bom", "urn:cdx:%s/1" % serial, "cited-document", comment, sha=digest(os.path.join(OUT, name)))


def realises(bom_ref):
    return ("correspondsTo", "urn:cdx:%s/1#%s" % (SERIAL["product"], bom_ref))


def deployment(coverage, name):
    tag = {"name": "tag-uri", "description": "A tag URI (RFC 4151)."}
    return {"type": "application", "bom-ref": "deployment:pg-lab", "name": "PostgreSQL lab server of the working group",
            "description": "PostgreSQL 18.7 with OpenSSL 3.5.9, built and run by lab/run_lab.sh. " + TITLE[name] + ". "
                           "It holds no real data.",
            "properties": props([("subjectType", "deployment"), ("coverage", coverage)]),
            "identifiers": ident("tag:pkic.org,2026:cbom-lab/postgresql", tag),
            "parties": [{"bom-ref": "party:document-author", "roles": [{"role": "author"}], "organization": AUTHOR}]}


def configured(name):
    e = evidence(name)
    s = {k: v["value"] for k, v in e["settings"].items()}
    suites = e["activeProbe"]["acceptedCipherSuites"]
    ends = [("endpointRole:client", "endpoint:lab-client"), ("endpointRole:server", "endpoint:postgres")]
    login = [("protocol", "PostgreSQL"), ("protocolVersion", "3.2")] + ends + [
        ("keyExchange", "none"), ("encryption", "none"), ("authentication", "SCRAM-SHA-256"),
        ("implementingLibrary", PG), ("connectsTo", "peer-not-recorded"), ("keysStoredIn", "sto-data"),
        ("terminatedBy", "workload")]
    comps = [openssl(),
             iface("svc-tls", "TLS on db.lab.internal:5432", "service", [
                 ("protocol", "TLS"), ("protocolVersion", ["1.2", "1.3"])] + ends + [
                 ("keyExchange", [GROUP[g] for g in s["ssl_groups"].split(":")]),
                 ("encryption", [CIPHER[x] for x in suites["1.3"]]
                  + [x for x in suites["1.2"] if not ("GCM" in x and "AES" in x or "CHACHA20" in x)]),
                 ("authentication", e["activeProbe"]["serverSignature"]),
                 realises("svc-tls"), ("connectsTo", "peer-not-recorded"), ("keysStoredIn", "sto-serverkey"),
                 ("integrationConstraints", "ssl_groups = '%s' (%s)." % (
                     s["ssl_groups"], e["settings"]["ssl_groups"]["source"])),
                 ("integrationConstraints", "The minimum version is TLS 1.2, where only the classical groups can be used. "
                                            "TLS 1.2 also permits the older cipher suites listed here."),
                 ("terminatedBy", "workload")]),
             iface("svc-login", "Password login of database users", "service", login + [realises("svc-login")]),
             iface("mgmt-sql", "Administration over SQL by the superuser 'postgres'", "management",
                   login + [realises("mgmt-sql")]),
             iface("sto-serverkey", "server.key in the data directory", "storage", [
                 ("encryption", "none"), ("keyWrapping", "none"), ("implementingLibrary", SSL),
                 realises("sto-serverkey")]),
             iface("sto-data", "Data directory", "storage", [
                 ("encryption", "none"), ("keyWrapping", "none"), ("implementingLibrary", PG), realises("sto-data")])]
    path = os.path.join(EV, name + ".json")
    return document(
        SERIAL[name][0],
        "DRAFT EXAMPLE CBOM, lifecycle stage 'configured'. A real lab server: " + TITLE[name] + ". The values were read from the "
        "running server, and the cipher suites were confirmed one at a time.",
        e["observedAt"], "operations", deployment("all", name), comps,
        [{"ref": "deployment:pg-lab", "dependsOn": [c["bom-ref"] for c in comps]},
         {"ref": "lib:openssl", "provides": ["svc-tls"]}],
        [cite(PRODUCT, "The product record of the release this server runs."),
         ref("configuration", REPO + "evidence/" + name + ".json", "configuration-source",
             "The settings and pg_hba.conf this record was read from: evidence/" + name + ".json.", sha=digest(path))])


def observed(name):
    e = evidence(name)
    sessions = [r for r in e["passiveCapture"] if "group" in r]

    def seen(key, table=None):
        return list(dict.fromkeys((table or {}).get(r[key], r[key]) for r in sessions))

    path = os.path.join(EV, name + ".json")
    tls = iface("svc-tls", "TLS on db.lab.internal:5432", "service", [
        ("protocol", "TLS"), ("protocolVersion", sorted(seen("version"))),
        ("endpointRole:client", "endpoint:lab-client"), ("endpointRole:server", "endpoint:postgres"),
        ("keyExchange", seen("group")), ("encryption", seen("cipherSuite", CIPHER)),
        ("authentication", e["activeProbe"]["serverSignature"]),
        ("implementingLibrary", SSL), realises("svc-tls"), ("connectsTo", "peer-not-recorded"),
        ("observationMethod", ["passive-sensor", "active-probe"]), ("observedAt", e["observedAt"]),
        ("integrationConstraints", "psql 18.7 offered X25519MLKEM768 and negotiated %s. The other groups come from test clients "
                                   "that were limited on purpose; the evidence states what each client offered."
         % sessions[0]["group"]),
        ("terminatedBy", "workload")],
        [ref("evidence", REPO + "evidence/" + name + ".json", "observation-evidence",
             "Each connection in the capture, and the active probe: evidence/" + name + ".json.", sha=digest(path))])
    return document(
        SERIAL[name][1],
        "DRAFT EXAMPLE CBOM, lifecycle stage 'observed'. The same lab server, seen from the network: " + TITLE[name] + ". The groups, "
        "versions and cipher suites come from a packet capture. The capture cannot show the certificate in TLS 1.3, so the "
        "signature algorithm comes from an active probe.",
        e["observedAt"], "discovery", deployment("partial", name), [tls],
        [{"ref": "deployment:pg-lab", "dependsOn": ["svc-tls"]}],
        [cite(PRODUCT, "The product record of the release this server runs."),
         cite("cbom-postgresql-lab-%s-configured.cdx.json" % name, "The configured record of the server at that time.")],
        "incomplete")


def main():
    os.makedirs(OUT, exist_ok=True)
    write(SBOM, sbom())
    write(PRODUCT, product())
    for name in TITLE:
        write("cbom-postgresql-lab-%s-configured.cdx.json" % name, configured(name))
        write("cbom-postgresql-lab-%s-observed.cdx.json" % name, observed(name))
    print("written to", OUT)


if __name__ == "__main__":
    main()
