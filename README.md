# ProxyFlow Suite v2.0

**Included Scripts:**  
- proxyflow.py → downloads public proxy lists, checks which ones work, and saves the active ones.  
- checker.py → tests working proxies, measures their speed, ping, and retrieves country information.  

**Author:** S3RGI09  

---

## Description

The ProxyFlow Suite is a set of scripts for managing public proxies. It allows you to:  

1. Download proxy lists from the internet.  
2. Filter proxies that actually work.  
3. Measure their download speed and response time (ping).  
4. Retrieve geographic information (country) for each proxy.  
5. Save all information in an organized file for later use.  

These scripts are **NOT intended for malicious use**. They should only be used for educational purposes, research, testing, or legal web scraping.  

---

## How the Scripts Work

### proxyflow.py
- Downloads proxies from public lists on the internet.  
- Filters proxies that respond to HTTP/HTTPS requests.  
- Saves working proxies in a file called working_proxies.txt.  
- Can optionally use multiple threads to speed up the process.  

### checker.py
- Reads the list of proxies from working_proxies.txt.  
- Tests if each proxy works with HTTPS.  
- Measures download speed and approximate ping.  
- Retrieves the country associated with each IP using ip-api.com.  
- Generates a final file checked_proxies.txt or CSV containing:  

```
IP, Port, Country, Speed (s), Ping (ms)
```

- Shows the status of each proxy in the console while testing.  

---

## Important Warnings

- Public proxies are **not secure**: many may be malicious or log your traffic.  
- **Do not use for spam, DDoS attacks, or illegal activities.**  
- Many websites block proxies: only a few will work, and most are down.  
- At best, only a small number of proxies will work, usually just over 10 from a large list.  
- Most proxies **do not fully support HTTPS** or use self-signed certificates.  
- Some proxies may **alter or log your traffic**.  
- For added safety, **use a VPN** when testing unknown proxies.  
- Always verify proxies before using them in any project.  
- Response time and speed may vary significantly depending on the proxy and the time of day.  

---

## Security Recommendations

- Do not use proxies to transmit sensitive information.  
- Limit request rates to avoid being blocked.  
- Use a short timeout (5 seconds recommended) when testing proxies.  
- Discard slow or high-latency proxies.  
- Consider using private proxies for important projects or production.  
- Never rely on public proxies for security or true anonymity.  

---

## Requirements

- Python 3.7+  
- Python library: requests  
- Internet access to download proxies and retrieve information from ip-api.com.  

---

## Basic Usage

### ProxyFlow
```
python proxyflow.py
```

- Downloads public proxies and generates working_proxies.txt.

### Checker
```
python checker.py
```

- Reads proxies from working_proxies.txt, tests them, measures speed and ping, and generates checked_proxies.txt.  

---

## Output File Format

- working_proxies.txt
```
IP:PORT
```
- checked_proxies.txt / CSV
```
IP,Port,Country,Speed(s),Ping(ms)
```
---

## Additional Notes

- Proxies are tested one by one for accuracy, so large lists may take time.  
- It is recommended to use proxies from reliable and updated sources.  
- Both scripts can be combined with other legal scraping projects to enhance connection privacy.  
- Always respect the terms of service of websites when using proxies.
