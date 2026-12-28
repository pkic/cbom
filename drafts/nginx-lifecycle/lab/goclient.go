// A second, independent TLS client (Go crypto/tls). Usage: goclient <P1|P2> <host:port>
package main

import (
	"crypto/tls"
	"fmt"
	"io"
	"os"
)

func main() {
	curves := map[string][]tls.CurveID{
		"P1": {tls.X25519MLKEM768, tls.X25519, tls.CurveP256},
		"P2": {tls.X25519MLKEM768},
	}[os.Args[1]]
	c, err := tls.Dial("tcp", os.Args[2], &tls.Config{InsecureSkipVerify: true,
		MinVersion: tls.VersionTLS13, MaxVersion: tls.VersionTLS13, CurvePreferences: curves})
	if err != nil {
		fmt.Println("failed:", err)
		return
	}
	fmt.Fprint(c, "GET / HTTP/1.0\r\n\r\n")
	io.Copy(io.Discard, c)
	fmt.Println("group:", c.ConnectionState().CurveID)
	c.Close()
}
