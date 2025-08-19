# -*- coding: utf-8 -*-
import argparse
import requests
import time
import re
import sys

def check_url(url):
    pattern = re.compile(r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?:/[^/]*)*$')
    return bool(pattern.match(url))

def get_args():
    parser = argparse.ArgumentParser(description="HTTP Benchmark Tool")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-H", "--hosts", help="Comma-separated hosts list")
    group.add_argument("-F", "--file", help="File with hosts list")
    parser.add_argument("-C", "--count", type=int, default=1, help="Requests count")
    parser.add_argument("-O", "--output", help="Output file")
    return parser.parse_args()

def read_hosts(file_path):
    with open(file_path, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def test_host(host, count):
    stats = {
        "Host": host,
        "Success": 0,
        "Failed": 0,
        "Errors": 0,
        "Min": 0,
        "Max": 0,
        "Avg": 0,
        "TotalTime": 0,
        "response_times": []  # Добавляем список для хранения времен ответов
    }
    
    for _ in range(count):
        try:
            start = time.time()
            response = requests.get(host, timeout=5)
            elapsed = (time.time() - start) * 1000
            
            stats["TotalTime"] += elapsed
            stats["response_times"].append(elapsed)  # Сохраняем время ответа
            
            if response.ok:
                stats["Success"] += 1
            else:
                stats["Failed"] += 1
                
        except requests.RequestException:
            stats["Errors"] += 1
    
    # Вычисляем Min, Max, Avg только если есть успешные запросы
    if stats["response_times"]:
        stats["Min"] = min(stats["response_times"])
        stats["Max"] = max(stats["response_times"])
        stats["Avg"] = stats["TotalTime"] / len(stats["response_times"])
    else:
        # Если все запросы завершились ошибкой
        stats["Min"] = 0
        stats["Max"] = 0
        stats["Avg"] = 0
    
    # Удаляем временный список
    del stats["response_times"]
    
    return stats

def show_stats(stats, output_file=None):
    output = (
        f"Host: {stats['Host']}\n"
        f"Success: {stats['Success']}\n"
        f"Failed: {stats['Failed']}\n"
        f"Errors: {stats['Errors']}\n"
        f"Min: {stats['Min']:.2f} ms\n"
        f"Max: {stats['Max']:.2f} ms\n"
        f"Avg: {stats['Avg']:.2f} ms\n"
        "----------------------------------\n"
    )
    
    if output_file:
        with open(output_file, 'a') as f:
            f.write(output)
    else:
        print(output)

def main():
    args = get_args()
    
    if args.hosts:
        hosts = [h.strip() for h in args.hosts.split(',')]
    else:
        hosts = read_hosts(args.file)
    
    bad_urls = [h for h in hosts if not check_url(h)]
    if bad_urls:
        print(f"Invalid URLs: {bad_urls}")
        sys.exit(1)
    
    if args.output:
        open(args.output, 'w').close()
    
    for host in hosts:
        result = test_host(host, args.count)
        show_stats(result, args.output)

if __name__ == "__main__":
    main()