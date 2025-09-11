import asyncio
import aiohttp
import random
import time
import os

print("ProxyFlow - by S3RGI09")

TARGET_URL = input("Enter the URL to check (e.g., http://example.com): ")
TIMEOUT = 10
WORKING_PROXIES_FILE = 'working_proxies.txt'
ALL_RESULTS_FILE = 'results.txt'

PROXY_SOURCES = [
    'https://www.proxy-list.download/api/v1/get?type=http',
    'https://www.proxy-list.download/api/v1/get?type=https',
    'https://www.proxy-list.download/api/v1/get?type=socks4',
    'https://www.proxy-list.download/api/v1/get?type=socks5',
    'https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt',
#   'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt',
    'https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
    'https://api.proxyscrape.com/v2/?request=getproxies&protocol=https&timeout=10000&country=all&ssl=all&anonymity=all',
    'https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks4&timeout=10000&country=all&ssl=all&anonymity=all',
    'https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5&timeout=10000&country=all&ssl=all&anonymity=all',
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (X11; Linux x86_64)",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)",
    "Mozilla/5.0 (Linux; Android 11; SM-G991B)",
    "Mozilla/5.0 (iPad; CPU OS 14_0 like Mac OS X)",
]

def fetch_proxies():
    import requests
    proxies = set()
    print("Downloading proxy lists...")
    for url in PROXY_SOURCES:
        try:
            res = requests.get(url, timeout=10)
            new_proxies = set(res.text.strip().splitlines())
            print(f"{len(new_proxies)} proxies from {url}")
            proxies.update(new_proxies)
        except Exception as e:
            print(f"Error fetching proxies from {url}: {e}")
    print(f"Total unique proxies: {len(proxies)}\n")
    return list(proxies)

def load_proxies_from_file(filepath):
    if not os.path.isfile(filepath):
        print(f"El archivo '{filepath}' no existe.")
        return []
    with open(filepath, "r") as f:
        proxies = [line.strip() for line in f if line.strip()]
    print(f"Cargados {len(proxies)} proxies desde el archivo '{filepath}'\n")
    return proxies

# --------- Async part starts here ------------

async def visit_with_proxy(session, proxy, results, working):
    proxy_url = f"http://{proxy}"
    headers = {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive'
    }

    try:
        start = time.time()
        async with session.get(TARGET_URL, proxy=proxy_url, headers=headers, timeout=TIMEOUT) as response:
            duration = round(time.time() - start, 2)
            if response.status == 200:
                result = f"{proxy} - OK - {duration}s"
                working.append(proxy)
                print(f"[{proxy}] ✅ OK - {duration}s")
            else:
                result = f"{proxy} - Status Code: {response.status} - {duration}s"
                print(f"[{proxy}] ⚠️ Status {response.status} - {duration}s")

    except asyncio.TimeoutError:
        result = f"{proxy} - ❌ Timeout"
        print(f"[{proxy}] ❌ Timeout")
    except aiohttp.ClientProxyConnectionError:
        result = f"{proxy} - ❌ Proxy Error"
        print(f"[{proxy}] ❌ Proxy Error")
    except Exception as e:
        result = f"{proxy} - ❌ Error: {str(e)}"
        print(f"[{proxy}] ❌ Error: {str(e)}")

    results.append(result)

async def run_async(proxies, max_concurrent=50):
    results = []
    working = []

    connector = aiohttp.TCPConnector(limit_per_host=max_concurrent, ssl=False)
    timeout = aiohttp.ClientTimeout(total=TIMEOUT+5)

    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        sem = asyncio.Semaphore(max_concurrent)

        async def sem_task(proxy):
            async with sem:
                await visit_with_proxy(session, proxy, results, working)

        tasks = [asyncio.create_task(sem_task(proxy)) for proxy in proxies]
        await asyncio.gather(*tasks)

    # Save all results
    with open(ALL_RESULTS_FILE, "w") as f:
        for r in results:
            f.write(r + "\n")

    # Save only working proxies
    with open(WORKING_PROXIES_FILE, "w") as f:
        for p in working:
            f.write(p + "\n")

    print(f"\n✅ Test complete. {len(results)} checked. {len(working)} working saved in '{WORKING_PROXIES_FILE}'.")

def main():
    print("Options for loading proxies: ")
    print("1) From local file")
    print("2) Download from online lists")
    option = input("Choose option (1 o 2): ").strip()

    if option == '1':
        filepath = input("Enter the full path to the proxy file: ").strip()
        proxies = load_proxies_from_file(filepath)
    elif option == '2':
        proxies = fetch_proxies()
    else:
        print("Invalid option. Exiting.")
        return

    if not proxies:
        print("No proxies loaded. Exiting..")
        return

    random.shuffle(proxies)
    asyncio.run(run_async(proxies, max_concurrent=50))

if __name__ == "__main__":
    main()
