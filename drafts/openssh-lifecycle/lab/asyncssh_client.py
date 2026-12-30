#!/usr/bin/env python3
"""A second SSH implementation as a client (AsyncSSH), at its defaults. Prints what it negotiated.
Usage: python3 asyncssh_client.py <port> <user> <private key>"""
import asyncio
import sys

import asyncssh


async def main(port, user, key):
    async with asyncssh.connect("127.0.0.1", int(port), username=user, client_keys=[key], known_hosts=None, config=None) as c:
        print("kex: algorithm: %s" % c.get_extra_info("kex_alg", "not reported"))
        print("server host key: %s" % c.get_server_host_key().get_algorithm())

asyncio.run(main(*sys.argv[1:4]))
