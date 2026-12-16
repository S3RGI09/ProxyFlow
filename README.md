# ProxyFlow

[![CI](https://github.com/S3RGI09/ProxyFlow/actions/workflows/ci.yml/badge.svg)](https://github.com/S3RGI09/ProxyFlow/actions/workflows/ci.yml)

**A Python toolkit for collecting and testing publicly listed proxy endpoints.**

ProxyFlow 2.0 contains two scripts: an asynchronous proxy-list collector/checker and a separate results checker that measures connection performance and retrieves approximate country information.

![Python](https://img.shields.io/badge/Python-3.7%2B-3776AB?logo=python&logoColor=white)
![Networking](https://img.shields.io/badge/Focus-Networking-blue)

## Components

| Script | Purpose |
| --- | --- |
| `proxyflow.py` | Fetches public proxy lists, tests endpoints asynchronously and writes results. |
| `checker.py` | Reads `working_proxies.txt`, tests HTTP connectivity and writes a CSV-style report. |

### ProxyFlow collector

The collector retrieves public lists for HTTP, HTTPS, SOCKS4 and SOCKS5 endpoints from configured online sources. It tests candidate endpoints and records results for later inspection.

### Checker

The secondary checker reads `working_proxies.txt`, tests each endpoint against a configured HTTP test service and writes `checked_proxies.txt` with IP, port, country, elapsed request time and an approximate TCP connection time.

Country information is requested from the external `ip-api.com` service.

## Requirements

- Python 3.7 or later
- Internet connectivity
- Python packages used by the scripts:

```bash
python3 -m pip install aiohttp requests urllib3
```

## Installation

```bash
git clone https://github.com/S3RGI09/ProxyFlow.git
cd ProxyFlow
```

## Usage

Run the collector:

```bash
python3 proxyflow.py
```

After the collector has produced its working-proxy list, run the secondary checker:

```bash
python3 checker.py
```

The checker expects `working_proxies.txt` in the current working directory and writes `checked_proxies.txt`.

## Output

The checker writes a CSV-style file with the following columns:

```csv
IP,Port,Country,Speed(s),Ping(ms)
```

The measured request time and TCP connection time are approximate indicators, not a guarantee of real-world throughput or latency.

## Security considerations

<blockquote>
Public proxies are untrusted infrastructure. Their operators may inspect, modify, record or intercept traffic. Do not send passwords, personal information, session cookies or other sensitive data through public proxies.
</blockquote>

Additional points:

- The current `checker.py` sends its test request with TLS certificate verification disabled (`verify=False`). This weakens HTTPS security and means the result must not be interpreted as a trusted TLS validation.
- The country lookup uses an external third-party service over HTTP.
- Proxy availability, ownership and behaviour can change without notice.
- A successful connectivity test does not establish anonymity, privacy, safety or suitability for production.
- Do not use proxies to bypass access controls, abuse services, send spam or conduct unauthorised activity. Respect service terms and applicable law.

Use the project for controlled testing, learning and research. Prefer infrastructure you own or explicitly trust for any sensitive or production workload.

## Limitations

- Public lists can be stale, duplicated or unreliable.
- Results depend on the target test endpoint, network conditions and timeout settings.
- Country information is approximate and depends on third-party IP geolocation data.
- The collector and secondary checker have different workflows and output formats.

## Contributing

Issues and pull requests are welcome. Include the operating system, Python version and relevant error output when reporting problems.

## License

See [LICENSE](LICENSE).


## Project resources

- [Changelog](CHANGELOG.md)
- [Contributing guidelines](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
