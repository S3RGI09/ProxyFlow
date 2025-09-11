import requests
import time
import socket
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

print("Checker - ProxyFlow Suite - by S3RGI09")

# --- CONFIG ---
input_file = 'working_proxies.txt'
output_file = 'checked_proxies.txt'
test_url = 'https://httpbin.org/ip'
timeout_seconds = 5

def get_country(ip):
    """Get the country of an IP using ip-api.com"""
    try:
        url = f"http://ip-api.com/json/{ip}"
        response = requests.get(url, timeout=timeout_seconds)
        data = response.json()
        if data['status'] == 'success':
            return data['country']
        else:
            return f"Not Found ({data.get('message', '')})"
    except Exception as e:
        return f"Error: {e}"

def ping_ip(ip, port=80, timeout=3):
    """Measures the connection time to a port to approximate the ping"""
    try:
        start = time.time()
        sock = socket.create_connection((ip, port), timeout=timeout)
        sock.close()
        end = time.time()
        return round((end - start) * 1000, 2)  # ms
    except:
        return None

# --- MAIN ---

with open(input_file, 'r') as f:
    proxies_list = [line.strip() for line in f if line.strip()]

checked_proxies = []

print(f"Testing {len(proxies_list)} proxies...\n")

for proxy in proxies_list:
    if ':' not in proxy:
        print(f"[SKIP] Formato inválido: {proxy}")
        continue
    ip, port = proxy.split(':')
    proxies = {
        'http': f'http://{proxy}',
        'https': f'http://{proxy}'
    }

    try:
        start = time.time()
        response = requests.get(test_url, proxies=proxies, timeout=timeout_seconds, verify=False)
        end = time.time()
        speed = round(end - start, 2)

        if response.status_code == 200:
            country = get_country(ip)
            ping = ping_ip(ip, int(port))
            checked_proxies.append({
                'ip': ip,
                'port': port,
                'country': country,
                'speed': speed,
                'ping': ping if ping is not None else "N/A"
            })
            print(f"[OK] {ip}:{port} | {country} | Speed: {speed}s | Ping: {ping}ms")
        else:
            print(f"[FAIL] Invalid proxy (status {response.status_code}): {proxy}")

    except Exception as e:
        print(f"[FAIL] Proxy failed: {proxy} | {e}")

with open(output_file, 'w') as f:
    f.write("IP,Port,Country,Speed(s),Ping(ms)\n")
    for p in checked_proxies:
        f.write(f"{p['ip']},{p['port']},{p['country']},{p['speed']},{p['ping']}\n")

print(f"\n{len(checked_proxies)} proxies work and were saved in {output_file}")
