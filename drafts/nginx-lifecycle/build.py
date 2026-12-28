#!/usr/bin/env python3
"""Draft example: nginx 1.30.6 at three lifecycle stages, with measured deployment values.

Writes one product record (implemented) with its SBOM, and for each of three configurations of the
same lab server a configured and an observed record. The product record is written from the public
source at tag release-1.30.6. The deployment records take their values from the files in evidence/,
which lab/run_lab.sh and lab/run_probes.sh wrote from a real server. The helpers are those of
drafts/postgres-lifecycle/build.py.

Usage: python3 drafts/nginx-lifecycle/build.py
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, EV = os.path.join(HERE, "examples"), os.path.join(HERE, "evidence")
P = "pkic:profile:"
STAMP = "2026-12-28T14:00:00Z"
REPO = "https://github.com/pkic/cbom/blob/main/drafts/nginx-lifecycle/"
AUTHOR = {"name": "PKI Consortium CBOM Profiles Working Group (worked example)",
          "url": [{"name": "website", "url": "https://pkic.org"}]}
NG = "pkg:github/nginx/nginx@release-1.30.6"
SSL = "pkg:generic/openssl@3.5.9"
DOC = "https://nginx.org/en/docs/http/"
ID = "90571836-0000-4000-8000-"
SERIAL = {"product": ID + "000000000001", "sbom": ID + "0000000000b0",
          "default": (ID + "c00000000001", ID + "0b0000000001"),
          "hybrid-off": (ID + "c00000000002", ID + "0b0000000002"),
          "hybrid-not-preferred": (ID + "c00000000003", ID + "0b0000000003")}
PRODUCT, SBOM = "cbom-nginx-1.30.6-product.cdx.json", "nginx-1.30.6-sbom.cdx.json"
# The TLS groups and signature schemes of an OpenSSL 3.5.9 default build. The lab negotiated the eight groups of the
# default server, and signed with ecdsa_secp256r1_sha256 and mldsa65.
GROUPS = ["X25519MLKEM768", "SecP256r1MLKEM768", "SecP384r1MLKEM1024", "MLKEM512", "MLKEM768", "MLKEM1024",
          "x25519", "secp256r1", "secp384r1", "secp521r1", "x448", "ffdhe2048", "ffdhe3072", "ffdhe4096",
          "ffdhe6144", "ffdhe8192"]
SIGS = ["ecdsa_secp256r1_sha256", "ecdsa_secp384r1_sha384", "ecdsa_secp521r1_sha512", "ed25519",
        "rsa_pss_rsae_sha256", "rsa_pss_rsae_sha384", "rsa_pss_rsae_sha512", "mldsa44", "mldsa65", "mldsa87"]
CIPHER = {"TLS_AES_256_GCM_SHA384": "AES-256-GCM", "TLS_AES_128_GCM_SHA256": "AES-128-GCM",
          "TLS_CHACHA20_POLY1305_SHA256": "ChaCha20-Poly1305",
          "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384": "AES-256-GCM"}
GROUP = {"X25519": "x25519", "prime256v1": "secp256r1", "X448": "x448"}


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


def only(*names):
    """The named purposes are available. The others do not arise at the interface, or have no post-quantum option."""
    every = ("key_establishment", "encryption", "entity_authentication", "data_integrity", "key_derivation",
             "non_repudiation", "key_protection")
    return purposes(**{n: "available" if n in names else NOT_PLANNED for n in every})


def product_interfaces():
    return [
        iface("svc-tls", "TLS on a listener with the ssl parameter (HTTPS)", "service", [
            ("protocol", "TLS"), ("protocolVersion", "1.3"),
            ("endpointRole:client", "endpoint:web-client"), ("endpointRole:server", "endpoint:nginx"),
            ("keyExchange", ["X25519MLKEM768", "x25519"]), ("encryption", "AES-256-GCM"),
            ("authentication", "deployment-defined"),
            ("protocolVersionsSupported", ["1.2", "1.3"]), ("keyExchangeSupported", GROUPS),
            ("authenticationSupported", SIGS),
            ("algorithmSelection", "ssl_ecdh_curve, ssl_ciphers, ssl_protocols and ssl_conf_command. The key type follows "
                                   "from the certificate in ssl_certificate; more than one certificate can be given."),
            ("enablementMethod", "already-enabled"), ("transitionMode", "side-by-side"),
            ("integrationConstraints", "The default is ssl_ecdh_curve auto. nginx then sets no group list, so the default of "
                                       "OpenSSL applies. In OpenSSL 3.5 that default starts with X25519MLKEM768."),
            ("integrationConstraints", "A configuration that sets ssl_ecdh_curve to classical groups only, such as "
                                       "X25519:prime256v1, switches the hybrid group off."),
            ("integrationConstraints", "ssl_ecdh_curve can also permit the hybrid group and prefer a classical one, for "
                                       "example X25519/X25519MLKEM768:prime256v1."),
            ("integrationConstraints", "In ssl_ecdh_curve a colon puts groups on the same level and a slash ranks them. With "
                                       "X25519MLKEM768:X25519, a client that sends a key share for X25519 only gets X25519."),
            ("integrationConstraints", "The hybrid group needs TLS 1.3. TLS 1.2 is permitted by default, so a TLS 1.2 client "
                                       "still negotiates a classical group."),
            ("integrationConstraints", "The variable $ssl_curve in a log_format records the negotiated group of each request."),
            ("keysStoredIn", "sto-serverkey"),
            ("trustServiceDependencies", ["certificate-authority", "random-bit-generator"]),
            ("terminatedBy", "workload")] + BASE + TLS_CAPABLE + [("defaultState", "disabled")],
            guide("ngx_http_ssl_module.html", "Where the operator supplies the server certificate and key.")),
        iface("svc-plain", "HTTP on a listener without the ssl parameter", "service", [
            ("protocol", "HTTP"), ("protocolVersion", "1.1"),
            ("endpointRole:client", "endpoint:web-client"), ("endpointRole:server", "endpoint:nginx"),
            ("keyExchange", "none"), ("encryption", "none"), ("authentication", "none"),
            ("implementingLibrary", NG), ("protocolVersionsSupported", ["1.0", "1.1"]),
            ("keyExchangeSupported", "none"), ("authenticationSupported", "none"),
            ("algorithmSelection", "The listen directives. The nginx.conf that the release installs listens on port 80 only, "
                                   "and its HTTPS server is commented out."),
            ("enablementMethod", "not-available"), ("transitionMode", "side-by-side"),
            ("integrationConstraints", "Protecting this traffic means adding a listener with the ssl parameter (svc-tls)."),
            ("keysStoredIn", "none"), ("trustServiceDependencies", "none"), ("terminatedBy", "none")]
            + BASE + only() + [("defaultState", "enabled")]),
        iface("svc-basic", "HTTP Basic login (auth_basic)", "service", [
            ("protocol", "HTTP"), ("protocolVersion", "1.1"),
            ("endpointRole:client", "endpoint:web-client"), ("endpointRole:server", "endpoint:nginx"),
            ("keyExchange", "none"), ("encryption", "none"), ("authentication", "deployment-defined"),
            ("implementingLibrary", NG), ("protocolVersionsSupported", ["1.0", "1.1"]),
            ("keyExchangeSupported", "none"),
            ("authenticationSupported", ["password, apr1 (salted MD5)", "password, SSHA (salted SHA-1)",
                                         "password, SHA (unsalted SHA-1)", "password, PLAIN (stored without a hash)",
                                         "password, crypt() of the C library"]),
            ("algorithmSelection", "The format of each entry in the file named by auth_basic_user_file."),
            ("integrationConstraints", "The client sends the password itself. Only svc-tls protects it on the network."),
            ("integrationConstraints", "The strongest formats are those of crypt() in the C library of the platform."),
            ("enablementMethod", "already-enabled"), ("transitionMode", "side-by-side"),
            ("keysStoredIn", "out-of-band"), ("trustServiceDependencies", "none"), ("terminatedBy", "workload")]
            + BASE + only("entity_authentication") + [("defaultState", "disabled")],
            guide("ngx_http_auth_basic_module.html", "The password file and its formats.")),
        iface("int-upstream-tls", "TLS to an upstream server (proxy_pass https://, uwsgi_pass suwsgi://)", "interconnect", [
            ("protocol", "TLS"), ("protocolVersion", "1.3"),
            ("endpointRole:client", "endpoint:nginx"), ("endpointRole:server", "endpoint:upstream-server"),
            ("keyExchange", "peer-defined"), ("encryption", "peer-defined"), ("authentication", "peer-defined"),
            ("protocolVersionsSupported", ["1.2", "1.3"]), ("keyExchangeSupported", GROUPS),
            ("authenticationSupported", SIGS),
            ("algorithmSelection", "proxy_ssl_protocols and proxy_ssl_ciphers. No directive of its own sets the groups: nginx "
                                   "offers the OpenSSL defaults, X25519MLKEM768 first. proxy_ssl_conf_command can pass a "
                                   "Groups command to OpenSSL."),
            ("enablementMethod", "already-enabled"), ("transitionMode", "side-by-side"),
            ("integrationConstraints", "proxy_ssl_verify is off by default, so nginx does not verify the certificate of the "
                                       "upstream server. The lab confirmed this with a self-signed certificate."),
            ("keysStoredIn", "out-of-band"),
            ("trustServiceDependencies", ["certificate-authority", "random-bit-generator"]),
            ("terminatedBy", "workload")] + BASE + TLS_CAPABLE + [("defaultState", "disabled")]),
        iface("int-upstream-plain", "Connection to an upstream server without TLS (HTTP, FastCGI, uwsgi, SCGI, memcached)",
              "interconnect", [
            ("protocol", "HTTP"), ("protocolVersion", "1.1"),
            ("endpointRole:client", "endpoint:nginx"), ("endpointRole:server", "endpoint:upstream-server"),
            ("keyExchange", "none"), ("encryption", "none"), ("authentication", "none"),
            ("implementingLibrary", NG), ("protocolVersionsSupported", ["1.0", "1.1"]),
            ("keyExchangeSupported", "none"), ("authenticationSupported", "none"),
            ("algorithmSelection", "The scheme of the upstream address. This build has no TLS option for FastCGI, SCGI or "
                                   "memcached."),
            ("enablementMethod", "not-available"), ("transitionMode", "side-by-side"),
            ("integrationConstraints", "Often used on one host or inside a private network. The traffic is in clear there."),
            ("keysStoredIn", "none"), ("trustServiceDependencies", "none"), ("terminatedBy", "none")]
            + BASE + only() + [("defaultState", "disabled")]),
        iface("int-ocsp", "OCSP requests to the responder of a CA (ssl_stapling, ssl_ocsp)", "interconnect", [
            ("protocol", "OCSP"), ("protocolVersion", "1"),
            ("endpointRole:client", "endpoint:nginx"), ("endpointRole:server", "endpoint:ocsp-responder"),
            ("keyExchange", "none"), ("encryption", "none"), ("authentication", "peer-defined"),
            ("protocolVersionsSupported", "1"), ("keyExchangeSupported", "none"), ("authenticationSupported", SIGS),
            ("algorithmSelection", "The CA chooses the algorithm that signs the answer."),
            ("enablementMethod", "already-enabled"), ("transitionMode", "side-by-side"),
            ("integrationConstraints", "Plain HTTP only. The signature on the answer protects it."),
            ("integrationConstraints", "ssl_stapling_verify is off by default, so nginx staples an answer without verifying "
                                       "its signature. The TLS client can still verify it."),
            ("integrationConstraints", "The request names the certificate with SHA-1, which only serves as an identifier."),
            ("keysStoredIn", "none"), ("trustServiceDependencies", "revocation-responder"),
            ("terminatedBy", "workload")] + BASE + only("entity_authentication", "data_integrity")
            + [("defaultState", "disabled")]),
        iface("sto-serverkey", "Private key of the server certificate (ssl_certificate_key)", "storage", [
            ("encryption", "deployment-defined"), ("keyWrapping", "none"), ("keyWrappingSupported", "none"),
            ("implementingLibrary", SSL),
            ("algorithmSelection", "The operator chooses the format of the key file. ssl_password_file supplies the "
                                   "passphrases of an encrypted one."),
            ("integrationConstraints", "Instead of a file, engine: and store: values take the key from an OpenSSL engine or "
                                       "provider, such as one for an HSM."),
            ("enablementMethod", "not-available"), ("transitionMode", "unknown"),
            ("keysStoredIn", "out-of-band"), ("trustServiceDependencies", "none")]
            + BASE + only() + [("defaultState", "disabled")],
            guide("ngx_http_ssl_module.html", "ssl_certificate_key and ssl_password_file.")),
        iface("sto-tickets", "TLS session tickets, which the server encrypts and the client keeps", "storage", [
            ("encryption", "AES-256-CBC"), ("integrityProtection", "HMAC-SHA-256"),
            ("keyWrapping", "none"), ("keyWrappingSupported", "none"), ("implementingLibrary", SSL),
            ("algorithmSelection", "Fixed, apart from the key size: a file of 48 bytes in ssl_session_ticket_key gives "
                                   "AES-128-CBC, and one of 80 bytes AES-256-CBC."),
            ("integrationConstraints", "Without a key file, OpenSSL makes the ticket keys when nginx loads its configuration. "
                                       "With a shared ssl_session_cache, nginx makes them itself and replaces them."),
            ("integrationConstraints", "ssl_session_tickets off removes this interface."),
            ("enablementMethod", "already-enabled"), ("transitionMode", "unknown"),
            ("keysStoredIn", "product-managed"), ("trustServiceDependencies", "random-bit-generator")]
            + BASE + only("encryption", "data_integrity") + [("defaultState", "enabled")]),
    ]


def product_subject(pairs):
    return {"type": "application", "bom-ref": "app:nginx", "name": "nginx", "version": "1.30.6",
            "licenses": [{"license": {"id": "BSD-2-Clause"}}],
            "description": "The nginx web server built from the source release with OpenSSL 3.5.9 and the HTTP SSL module. "
                           "The build has no HTTP/2, HTTP/3, gRPC, mail or stream modules. Described by the working group "
                           "from the public source, not by the nginx project.",
            "properties": props(pairs), "identifiers": ident(NG),
            "parties": [{"bom-ref": "party:document-author", "roles": [{"role": "author"}], "organization": AUTHOR},
                        {"bom-ref": "party:supplier", "roles": [{"role": "supplier"}],
                         "organization": {"name": "nginx project (F5, Inc.)",
                                          "url": [{"name": "website", "url": "https://nginx.org"}]}}]}


def product():
    comps = [openssl()] + product_interfaces()
    names = [c["bom-ref"] for c in comps[1:]]
    return document(
        SERIAL["product"],
        "DRAFT EXAMPLE CBOM, lifecycle stage 'implemented'. nginx 1.30.6 built with OpenSSL 3.5.9. Real values from the "
        "public source at tag release-1.30.6, partly confirmed on a lab server. Not reviewed by the nginx project. The "
        "default TLS configuration permits the hybrid group X25519MLKEM768 and prefers it.",
        STAMP, "build",
        product_subject([("subjectType", "product"), ("coverage", "all"), ("productCertificationScheme", "none"),
                         ("absent:management-interface", "configured-out-of-band"),
                         ("absent:vulnerability-statements", "not-published"), ("absent:roadmap", "not-published")]),
        comps,
        [{"ref": "app:nginx", "dependsOn": ["lib:openssl"] + names},
         {"ref": "lib:openssl", "provides": ["svc-tls", "int-upstream-tls", "int-ocsp"]},
         {"ref": "svc-tls", "dependsOn": ["sto-serverkey", "sto-tickets"]}],
        [ref("bom", "urn:cdx:%s/1" % SERIAL["sbom"], "sbom", "Companion SBOM: examples/" + SBOM + ".",
             sha=digest(os.path.join(OUT, SBOM))),
         ref("advisories", "https://nginx.org/en/security_advisories.html", "advisories",
             "Security advisories of the nginx project.", "web-page"),
         ref("security-contact", "https://github.com/nginx/nginx/blob/release-1.30.6/SECURITY.md", "security-contact",
             "How to report a security problem.", "web-page"),
         ref("documentation", "https://nginx.org/en/download.html", "support-lifecycle",
             "The current mainline and stable versions, and the legacy ones.", "web-page")])


def sbom():
    return document(SERIAL["sbom"], "DRAFT EXAMPLE SBOM for nginx 1.30.6 built with OpenSSL 3.5.9. Lists only the library "
                    "that the CBOM names, so its composition is incomplete.", STAMP, "build", product_subject([]),
                    [openssl()], [{"ref": "app:nginx", "dependsOn": ["lib:openssl"]}], [], "incomplete")


# ---------------------------------------------------- the deployment records ---
TITLE = {"default": "no ssl_ecdh_curve line, so the default of OpenSSL applies",
         "hybrid-off": "ssl_ecdh_curve set to classical groups only",
         "hybrid-not-preferred": "ssl_ecdh_curve permits the hybrid group and prefers X25519"}
PREFERENCE = {
    "default": "The server prefers X25519MLKEM768: it chose this group whenever the client offered it.",
    "hybrid-off": "The server does not permit X25519MLKEM768. A client that offers only this group cannot connect.",
    "hybrid-not-preferred": "The server prefers X25519 to X25519MLKEM768: it chose X25519 whenever the client offered both."}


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
    return {"type": "application", "bom-ref": "deployment:nginx-lab", "name": "nginx lab server of the working group",
            "description": "nginx 1.30.6 with OpenSSL 3.5.9, built and run by the scripts in lab/. Configuration: "
                           + TITLE[name] + ". It holds no real data.",
            "properties": props([("subjectType", "deployment"), ("coverage", coverage)]
                                + [("absent:management-interface",
                                    "configured-out-of-band" if coverage == "all" else "not-reached")]),
            "identifiers": ident("tag:pkic.org,2026:cbom-lab/nginx", tag),
            "parties": [{"bom-ref": "party:document-author", "roles": [{"role": "author"}], "organization": AUTHOR}]}


def configured(name):
    e = evidence("probe-" + name)
    suites = e["acceptedCipherSuites"]
    comps = [openssl(),
             iface("svc-tls", "TLS on web.lab.internal:8443", "service", [
                 ("protocol", "TLS"), ("protocolVersion", ["1.2", "1.3"]),
                 ("endpointRole:client", "endpoint:lab-client"), ("endpointRole:server", "endpoint:nginx"),
                 ("keyExchange", [GROUP.get(g, g) for g in e["acceptedGroups"]]),
                 ("encryption", [CIPHER[x] for x in suites["1.3"]]
                  + [x for x in suites["1.2"] if not ("GCM" in x and "AES" in x or "CHACHA20" in x)]),
                 ("authentication", e["serverSignature"]),
                 realises("svc-tls"), ("connectsTo", "peer-not-recorded"), ("keysStoredIn", "sto-serverkey"),
                 ("integrationConstraints", "ssl_ecdh_curve: %s." % e["ssl_ecdh_curve"]),
                 ("integrationConstraints", PREFERENCE[name]),
                 ("integrationConstraints", "TLS 1.2 is permitted, where only the classical groups can be used. It also "
                                            "permits the older cipher suites listed here."),
                 ("terminatedBy", "workload")]),
             iface("sto-serverkey", "Key file of the server certificate", "storage", [
                 ("encryption", "none"), ("keyWrapping", "none"), ("implementingLibrary", SSL),
                 realises("sto-serverkey")])]
    path = os.path.join(EV, "probe-" + name + ".json")
    return document(
        SERIAL[name][0],
        "DRAFT EXAMPLE CBOM, lifecycle stage 'configured'. A real lab server: " + TITLE[name] + ". The groups and cipher suites "
        "were confirmed one at a time. Session tickets are off, and no other listener, upstream or OCSP is configured.",
        e["probedAt"], "operations", deployment("all", name), comps,
        [{"ref": "deployment:nginx-lab", "dependsOn": [c["bom-ref"] for c in comps]},
         {"ref": "lib:openssl", "provides": ["svc-tls"]}],
        [cite(PRODUCT, "The product record of the release this server runs."),
         ref("configuration", REPO + "evidence/probe-" + name + ".json", "configuration-source",
             "The setting and what the server accepted: evidence/probe-" + name + ".json. lab/run_probes.sh holds the full "
             "configuration.", sha=digest(path))])


def observed(name):
    e = evidence(name)
    sessions = [r for r in e["passiveCapture"] if "group" in r]
    both = next(r for r in sessions if r["client"].startswith("P1 openssl"))
    alone = next(r for r in e["passiveCapture"] if r["client"].startswith("P2 openssl"))

    def seen(key, table=None):
        return list(dict.fromkeys((table or {}).get(r[key], r[key]) for r in sessions))

    path = os.path.join(EV, name + ".json")
    tls = iface("svc-tls", "TLS on web.lab.internal:8443", "service", [
        ("protocol", "TLS"), ("protocolVersion", sorted(seen("version"))),
        ("endpointRole:client", "endpoint:lab-client"), ("endpointRole:server", "endpoint:nginx"),
        ("keyExchange", seen("group")), ("encryption", seen("cipherSuite", CIPHER)),
        ("authentication", evidence("probe-" + name)["serverSignature"]),
        ("implementingLibrary", SSL), realises("svc-tls"), ("connectsTo", "peer-not-recorded"),
        ("observationMethod", ["passive-sensor", "active-probe"]), ("observedAt", e["observedAt"]),
        ("integrationConstraints", "A client that offered both X25519MLKEM768 and x25519 negotiated %s." % both["group"]),
        ("integrationConstraints", "A client that offered only X25519MLKEM768 " + (
            "negotiated it." if "group" in alone else "was refused (alert %d)." % alone["alert"])),
        ("integrationConstraints", "Every connection came from a test client. Some were limited on purpose to a classical "
                                   "group or to TLS 1.2; the evidence states what each one offered."),
        ("terminatedBy", "workload")],
        [ref("evidence", REPO + "evidence/" + name + ".json", "observation-evidence",
             "Each connection in the capture: evidence/" + name + ".json.", sha=digest(path))])
    return document(
        SERIAL[name][1],
        "DRAFT EXAMPLE CBOM, lifecycle stage 'observed'. The same lab server, seen from the network: " + TITLE[name] + ". The "
        "groups, versions and cipher suites come from a packet capture. The capture cannot show the certificate in TLS "
        "1.3, so the signature algorithm comes from an active probe.",
        e["observedAt"], "discovery", deployment("partial", name), [tls],
        [{"ref": "deployment:nginx-lab", "dependsOn": ["svc-tls"]}],
        [cite(PRODUCT, "The product record of the release this server runs."),
         cite("cbom-nginx-lab-%s-configured.cdx.json" % name, "The configured record of the same configuration.")],
        "incomplete")


def main():
    os.makedirs(OUT, exist_ok=True)
    write(SBOM, sbom())
    write(PRODUCT, product())
    for name in TITLE:
        write("cbom-nginx-lab-%s-configured.cdx.json" % name, configured(name))
        write("cbom-nginx-lab-%s-observed.cdx.json" % name, observed(name))
    print("written to", OUT)


if __name__ == "__main__":
    main()
