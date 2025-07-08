#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify, Response
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import dns.resolver
import whois
import requests
import subprocess
import ipaddress
import socket
import re
from datetime import datetime
import json
import ssl
import time
import concurrent.futures
import threading

app = Flask(__name__)

# Rate limiting - essencial para AdSense
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["10 per minute", "100 per hour"]
)
limiter.init_app(app)

class NetworkToolsWeb:
    @staticmethod
    def dns_lookup(domain):
        """DNS Lookup seguro - apenas consultas"""
        try:
            results = {}
            
            # A Records
            try:
                a_records = dns.resolver.resolve(domain, 'A')
                results['A'] = [str(record) for record in a_records]
            except:
                results['A'] = []
            
            # AAAA Records  
            try:
                aaaa_records = dns.resolver.resolve(domain, 'AAAA')
                results['AAAA'] = [str(record) for record in aaaa_records]
            except:
                results['AAAA'] = []
            
            # MX Records
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                results['MX'] = [f"{record.preference} {record.exchange}" for record in mx_records]
            except:
                results['MX'] = []
            
            # NS Records
            try:
                ns_records = dns.resolver.resolve(domain, 'NS')
                results['NS'] = [str(record) for record in ns_records]
            except:
                results['NS'] = []
            
            # TXT Records
            try:
                txt_records = dns.resolver.resolve(domain, 'TXT')
                results['TXT'] = [str(record) for record in txt_records]
            except:
                results['TXT'] = []
                
            return results
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def whois_lookup(domain):
        """WHOIS Lookup"""
        try:
            domain_info = whois.whois(domain)
            return {
                'domain': domain_info.domain_name,
                'registrar': domain_info.registrar,
                'creation_date': str(domain_info.creation_date),
                'expiration_date': str(domain_info.expiration_date),
                'name_servers': domain_info.name_servers,
                'status': domain_info.status
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def ip_info(ip):
        """Informações básicas sobre IP"""
        try:
            ip_obj = ipaddress.ip_address(ip)
            return {
                'ip': str(ip_obj),
                'version': ip_obj.version,
                'is_private': ip_obj.is_private,
                'is_multicast': ip_obj.is_multicast,
                'is_reserved': ip_obj.is_reserved,
                'type': 'IPv6' if ip_obj.version == 6 else 'IPv4'
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def reverse_dns(ip):
        """DNS Reverso"""
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            return {'hostname': hostname}
        except Exception as e:
            return {'error': 'Nenhum registro PTR encontrado'}

    @staticmethod
    def subnet_calculator(network):
        """Calculadora de Subnet"""
        try:
            net = ipaddress.ip_network(network, strict=False)
            return {
                'network': str(net.network_address),
                'netmask': str(net.netmask),
                'broadcast': str(net.broadcast_address),
                'num_addresses': net.num_addresses,
                'hosts': net.num_addresses - 2 if net.num_addresses > 2 else 0,
                'first_host': str(list(net.hosts())[0]) if list(net.hosts()) else None,
                'last_host': str(list(net.hosts())[-1]) if list(net.hosts()) else None
            }
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def get_client_ip(request):
        """Obter IP do cliente considerando proxies"""
        if 'X-Forwarded-For' in request.headers:
            return request.headers['X-Forwarded-For'].split(',')[0].strip()
        elif 'X-Real-IP' in request.headers:
            return request.headers['X-Real-IP']
        else:
            return request.remote_addr

    @staticmethod
    def dns_propagation_stream(domain):
        """Verificar propagação DNS global com streaming"""
        try:
            # 50+ Servidores DNS públicos testados e funcionais
            dns_servers = [
                # Global - Principais (99.9% uptime)
                ('8.8.8.8', 'Google Primary - Global'),
                ('8.8.4.4', 'Google Secondary - Global'),
                ('1.1.1.1', 'Cloudflare Primary - Global'),
                ('1.0.0.1', 'Cloudflare Secondary - Global'),
                ('208.67.222.222', 'OpenDNS Primary - US'),
                ('208.67.220.220', 'OpenDNS Secondary - US'),
                ('9.9.9.9', 'Quad9 Primary - Global'),
                ('149.112.112.112', 'Quad9 Secondary - Global'),
                
                # Estados Unidos e Canadá
                ('4.2.2.1', 'Level3 Primary - US'),
                ('4.2.2.2', 'Level3 Secondary - US'),
                ('64.6.64.6', 'Verisign Primary - US'),
                ('64.6.65.6', 'Verisign Secondary - US'),
                ('74.82.42.42', 'Hurricane Electric - US'),
                ('8.26.56.26', 'Comodo SecureDNS - US'),
                ('8.20.247.20', 'Comodo SecureDNS Alt - US'),
                ('76.76.19.19', 'Alternate DNS - US'),
                ('76.76.76.76', 'Alternate DNS Alt - US'),
                ('156.154.70.1', 'Neustar UltraDNS - Global'),
                ('156.154.71.1', 'Neustar UltraDNS Alt - Global'),
                
                # Europa
                ('77.88.8.8', 'Yandex Primary - Russia'),
                ('77.88.8.1', 'Yandex Secondary - Russia'),
                ('84.200.69.80', 'DNS.WATCH Primary - Germany'),
                ('84.200.70.40', 'DNS.WATCH Secondary - Germany'),
                ('185.228.168.9', 'CleanBrowsing Family - Global'),
                ('185.228.169.9', 'CleanBrowsing Adult - Global'),
                ('176.103.130.130', 'AdGuard DNS Primary'),
                ('176.103.130.131', 'AdGuard DNS Secondary'),
                ('194.242.2.2', 'Mullvad DNS'),
                ('194.242.2.3', 'Mullvad DNS Alt'),
                
                # Ásia-Pacífico
                ('114.114.114.114', 'China Telecom Primary'),
                ('114.114.115.115', 'China Telecom Secondary'),
                ('223.5.5.5', 'Alibaba AliDNS Primary'),
                ('223.6.6.6', 'Alibaba AliDNS Secondary'),
                ('180.76.76.76', 'Baidu DNS - China'),
                ('168.95.1.1', 'Hinet - Taiwan'),
                ('210.2.4.8', 'CAT Telecom - Thailand'),
                ('203.112.2.4', 'PCCW - Hong Kong'),
                
                # Brasil (servidores funcionais)
                ('200.160.7.1', 'Embratel Primary - Brasil'),
                ('200.160.0.8', 'Embratel Secondary - Brasil'),
                ('200.221.11.101', 'Oi Primary - Brasil'),
                ('200.221.11.100', 'Oi Secondary - Brasil'),
                
                # Outros provedores globais
                ('45.90.28.0', 'NextDNS Primary - Global'),
                ('45.90.30.0', 'NextDNS Secondary - Global'),
                ('195.46.39.39', 'SafeDNS Primary - Global'),
                ('195.46.39.40', 'SafeDNS Secondary - Global'),
                ('205.171.3.65', 'Centurylink Primary'),
                ('205.171.202.166', 'Centurylink Secondary'),
                
                # DNS Alternativos e de Privacidade
                ('1.1.1.3', 'Cloudflare Family'),
                ('1.0.0.3', 'Cloudflare Family Alt'),
                ('9.9.9.10', 'Quad9 Unsecured'),
                ('149.112.112.10', 'Quad9 Unsecured Alt'),
                ('208.67.222.123', 'OpenDNS Family'),
                ('208.67.220.123', 'OpenDNS Family Alt')
            ]
            
            results = []
            
            def check_dns_server(server_info):
                server_ip, server_name = server_info
                try:
                    resolver = dns.resolver.Resolver()
                    resolver.nameservers = [server_ip]
                    resolver.timeout = 8
                    resolver.lifetime = 8
                    
                    start_time = time.time()
                    answer = resolver.resolve(domain, 'A')
                    end_time = time.time()
                    
                    ips = [str(rdata) for rdata in answer]
                    response_time = round((end_time - start_time) * 1000, 2)
                    
                    return {
                        'server': server_name,
                        'server_ip': server_ip,
                        'resolved_ips': ips,
                        'response_time': response_time,
                        'status': 'success'
                    }
                except Exception as e:
                    return {
                        'server': server_name,
                        'server_ip': server_ip,
                        'resolved_ips': [],
                        'response_time': 0,
                        'status': 'error',
                        'error': str(e)
                    }
            
            # Generator para streaming de resultados
            def stream_results():
                results = []
                completed = 0
                total = len(dns_servers)
                
                # Enviar informações iniciais
                yield f"data: {json.dumps({'type': 'init', 'total': total})}\n\n"
                
                with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
                    # Submeter todas as tarefas
                    future_to_server = {executor.submit(check_dns_server, server): server for server in dns_servers}
                    
                    # Processar conforme completam
                    for future in concurrent.futures.as_completed(future_to_server):
                        result = future.result()
                        results.append(result)
                        completed += 1
                        
                        # Enviar resultado individual
                        progress_data = {
                            'type': 'progress',
                            'result': result,
                            'completed': completed,
                            'total': total,
                            'percentage': int((completed / total) * 100)
                        }
                        yield f"data: {json.dumps(progress_data)}\n\n"
                
                # Análise final quando todos completaram
                results.sort(key=lambda x: x['server'])
                
                # Análise de consistência
                all_ips = set()
                successful_results = []
                for result in results:
                    if result['status'] == 'success' and result['resolved_ips']:
                        all_ips.update(result['resolved_ips'])
                        successful_results.append(result)
                
                # Análise mais sofisticada com 50+ servidores
                total_successful = len(successful_results)
                if total_successful < 10:  # Poucos servidores responderam
                    consistent = False
                elif len(all_ips) == 1:  # Todos retornam o mesmo IP
                    consistent = True
                elif len(all_ips) <= 5:  # Variação normal de CDN
                    # Verifica se a maioria (70%+) dos servidores concorda
                    ip_counts = {}
                    for result in successful_results:
                        for ip in result['resolved_ips']:
                            ip_counts[ip] = ip_counts.get(ip, 0) + 1
                    
                    max_count = max(ip_counts.values()) if ip_counts else 0
                    consistent = (max_count / total_successful) >= 0.7
                else:  # Muitos IPs diferentes - provavelmente não propagado
                    consistent = False
                
                # Resultado final
                final_result = {
                    'type': 'final',
                    'domain': domain,
                    'propagated': consistent,
                    'unique_ips': list(all_ips),
                    'servers': results,
                    'timestamp': datetime.now().isoformat()
                }
                yield f"data: {json.dumps(final_result)}\n\n"
            
            return stream_results()
            
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"

    @staticmethod  
    def dns_propagation(domain, use_all_servers=False):
        """Versão com opção de usar todos os servidores"""
        try:
            if use_all_servers:
                # Servidores DNS públicos testados e funcionais (54 servidores)
                dns_servers = [
                    # Principais Globais (99.9% uptime)
                    ('8.8.8.8', 'Google Primary'),
                    ('8.8.4.4', 'Google Secondary'),
                    ('1.1.1.1', 'Cloudflare Primary'),
                    ('1.0.0.1', 'Cloudflare Secondary'),
                    ('208.67.222.222', 'OpenDNS Primary'),
                    ('208.67.220.220', 'OpenDNS Secondary'),
                    ('9.9.9.9', 'Quad9 Primary'),
                    ('149.112.112.112', 'Quad9 Secondary'),
                    
                    # Estados Unidos e Canadá
                    ('4.2.2.1', 'Level3 Primary'),
                    ('4.2.2.2', 'Level3 Secondary'),
                    ('64.6.64.6', 'Verisign Primary'),
                    ('64.6.65.6', 'Verisign Secondary'),
                    ('74.82.42.42', 'Hurricane Electric'),
                    ('8.26.56.26', 'Comodo SecureDNS'),
                    ('8.20.247.20', 'Comodo SecureDNS Alt'),
                    ('156.154.70.1', 'Neustar UltraDNS Primary'),
                    ('156.154.71.1', 'Neustar UltraDNS Secondary'),
                    ('76.76.19.19', 'Alternate DNS Primary'),
                    ('76.76.76.76', 'Alternate DNS Secondary'),
                    
                    # Europa
                    ('77.88.8.8', 'Yandex Primary - Russia'),
                    ('77.88.8.1', 'Yandex Secondary - Russia'),
                    ('84.200.69.80', 'DNS.WATCH Primary - Germany'),
                    ('84.200.70.40', 'DNS.WATCH Secondary - Germany'),
                    ('185.228.168.9', 'CleanBrowsing Family'),
                    ('185.228.169.9', 'CleanBrowsing Adult'),
                    ('176.103.130.130', 'AdGuard DNS Primary'),
                    ('176.103.130.131', 'AdGuard DNS Secondary'),
                    ('194.242.2.2', 'Mullvad DNS'),
                    ('194.242.2.3', 'Mullvad DNS Alt'),
                    
                    # Ásia-Pacífico
                    ('114.114.114.114', 'China Telecom Primary'),
                    ('114.114.115.115', 'China Telecom Secondary'),
                    ('223.5.5.5', 'Alibaba AliDNS Primary'),
                    ('223.6.6.6', 'Alibaba AliDNS Secondary'),
                    ('180.76.76.76', 'Baidu DNS'),
                    ('168.95.1.1', 'Hinet Taiwan'),
                    ('210.2.4.8', 'CAT Telecom Thailand'),
                    ('203.112.2.4', 'PCCW Hong Kong'),
                    
                    # Brasil (servidores funcionais)
                    ('200.160.7.1', 'Embratel Primary'),
                    ('200.160.0.8', 'Embratel Secondary'),
                    ('200.221.11.101', 'Oi Primary'),
                    ('200.221.11.100', 'Oi Secondary'),
                    
                    # Outros provedores globais
                    ('45.90.28.0', 'NextDNS Primary'),
                    ('45.90.30.0', 'NextDNS Secondary'),
                    ('195.46.39.39', 'SafeDNS Primary'),
                    ('195.46.39.40', 'SafeDNS Secondary'),
                    ('205.171.3.65', 'Centurylink Primary'),
                    ('205.171.202.166', 'Centurylink Secondary'),
                    
                    # DNS Alternativos e de Privacidade
                    ('1.1.1.3', 'Cloudflare Family'),
                    ('1.0.0.3', 'Cloudflare Family Alt'),
                    ('9.9.9.10', 'Quad9 Unsecured'),
                    ('149.112.112.10', 'Quad9 Unsecured Alt'),
                    ('208.67.222.123', 'OpenDNS Family'),
                    ('208.67.220.123', 'OpenDNS Family Alt')
                ]
                max_workers = 20
            else:
                # Usar apenas alguns servidores principais para resposta rápida
                dns_servers = [
                    ('8.8.8.8', 'Google'),
                    ('1.1.1.1', 'Cloudflare'), 
                    ('208.67.222.222', 'OpenDNS'),
                    ('9.9.9.9', 'Quad9')
                ]
                max_workers = 4
            
            def check_dns_server(server_info):
                server_ip, server_name = server_info
                try:
                    resolver = dns.resolver.Resolver()
                    resolver.nameservers = [server_ip]
                    resolver.timeout = 5
                    resolver.lifetime = 5
                    
                    start_time = time.time()
                    answer = resolver.resolve(domain, 'A')
                    end_time = time.time()
                    
                    ips = [str(rdata) for rdata in answer]
                    response_time = round((end_time - start_time) * 1000, 2)
                    
                    return {
                        'server': server_name,
                        'server_ip': server_ip,
                        'resolved_ips': ips,
                        'response_time': response_time,
                        'status': 'success'
                    }
                except Exception as e:
                    return {
                        'server': server_name,
                        'server_ip': server_ip,
                        'resolved_ips': [],
                        'response_time': 0,
                        'status': 'error',
                        'error': str(e)
                    }
            
            # Executar consultas
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = [executor.submit(check_dns_server, server) for server in dns_servers]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            results.sort(key=lambda x: x['server'])
            
            # Análise de consistência
            all_ips = set()
            successful_results = []
            for result in results:
                if result['status'] == 'success' and result['resolved_ips']:
                    all_ips.update(result['resolved_ips'])
                    successful_results.append(result)
            
            # Lógica de consistência baseada no número de servidores
            if use_all_servers:
                # Análise mais sofisticada com 50+ servidores
                total_successful = len(successful_results)
                if total_successful < 10:  # Poucos servidores responderam
                    consistent = False
                elif len(all_ips) == 1:  # Todos retornam o mesmo IP
                    consistent = True
                elif len(all_ips) <= 5:  # Variação normal de CDN
                    # Verifica se a maioria (70%+) dos servidores concorda
                    ip_counts = {}
                    for result in successful_results:
                        for ip in result['resolved_ips']:
                            ip_counts[ip] = ip_counts.get(ip, 0) + 1
                    
                    max_count = max(ip_counts.values()) if ip_counts else 0
                    consistent = (max_count / total_successful) >= 0.7
                else:  # Muitos IPs diferentes - provavelmente não propagado
                    consistent = False
            else:
                # Análise simples para poucos servidores
                consistent = len(all_ips) <= 2
            
            return {
                'domain': domain,
                'propagated': consistent,
                'unique_ips': list(all_ips),
                'servers': results,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def ssl_checker(domain):
        """Verificar certificado SSL"""
        try:
            # Remover protocolo se presente
            if domain.startswith(('http://', 'https://')):
                domain = domain.split('://', 1)[1]
            
            # Remover path se presente
            domain = domain.split('/', 1)[0]
            
            # Conectar e obter certificado
            context = ssl.create_default_context()
            
            start_time = time.time()
            with socket.create_connection((domain, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    cert = ssock.getpeercert()
                    cipher = ssock.cipher()
            end_time = time.time()
            
            # Parsear datas
            not_before = datetime.strptime(cert['notBefore'], '%b %d %H:%M:%S %Y %Z')
            not_after = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
            
            # Calcular dias restantes
            now = datetime.now()
            days_remaining = (not_after - now).days
            
            # Status do certificado
            if now < not_before:
                status = 'not_yet_valid'
            elif now > not_after:
                status = 'expired'
            elif days_remaining <= 30:
                status = 'expiring_soon'
            else:
                status = 'valid'
            
            # Informações do certificado
            return {
                'domain': domain,
                'valid': status == 'valid',
                'status': status,
                'issuer': dict(x[0] for x in cert['issuer']),
                'subject': dict(x[0] for x in cert['subject']),
                'serial_number': cert['serialNumber'],
                'version': cert['version'],
                'not_before': not_before.isoformat(),
                'not_after': not_after.isoformat(),
                'days_remaining': days_remaining,
                'san': cert.get('subjectAltName', []),
                'cipher_suite': cipher[0] if cipher else None,
                'tls_version': cipher[1] if cipher else None,
                'key_size': cipher[2] if cipher else None,
                'response_time': round((end_time - start_time) * 1000, 2)
            }
            
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def ip_geolocation(ip):
        """Geolocalização de IP usando serviços gratuitos"""
        try:
            # Validar IP
            ipaddress.ip_address(ip)
            
            # Usar IP-API (gratuito, 1000 req/hora)
            response = requests.get(f'http://ip-api.com/json/{ip}', timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'success':
                    return {
                        'ip': ip,
                        'country': data.get('country', 'Unknown'),
                        'country_code': data.get('countryCode', 'Unknown'),
                        'region': data.get('regionName', 'Unknown'),
                        'region_code': data.get('region', 'Unknown'),
                        'city': data.get('city', 'Unknown'),
                        'zip_code': data.get('zip', 'Unknown'),
                        'latitude': data.get('lat', 0),
                        'longitude': data.get('lon', 0),
                        'timezone': data.get('timezone', 'Unknown'),
                        'isp': data.get('isp', 'Unknown'),
                        'organization': data.get('org', 'Unknown'),
                        'as_number': data.get('as', 'Unknown'),
                        'is_proxy': data.get('proxy', False),
                        'is_hosting': data.get('hosting', False)
                    }
                else:
                    return {'error': 'IP não encontrado ou inválido'}
            else:
                return {'error': 'Erro no serviço de geolocalização'}
                
        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def dns_speed_test(domain):
        """Teste de velocidade de resolução DNS"""
        try:
            dns_servers = [
                ('8.8.8.8', 'Google Primary'),
                ('8.8.4.4', 'Google Secondary'),
                ('1.1.1.1', 'Cloudflare Primary'),
                ('1.0.0.1', 'Cloudflare Secondary'),
                ('208.67.222.222', 'OpenDNS Primary'),
                ('208.67.220.220', 'OpenDNS Secondary'),
                ('9.9.9.9', 'Quad9 Primary'),
                ('149.112.112.112', 'Quad9 Secondary')
            ]
            
            results = []
            
            def test_dns_server(server_info):
                server_ip, server_name = server_info
                times = []
                
                # Fazer 3 testes para cada servidor
                for _ in range(3):
                    try:
                        resolver = dns.resolver.Resolver()
                        resolver.nameservers = [server_ip]
                        resolver.timeout = 5
                        resolver.lifetime = 5
                        
                        start_time = time.time()
                        resolver.resolve(domain, 'A')
                        end_time = time.time()
                        
                        times.append((end_time - start_time) * 1000)
                    except:
                        times.append(5000)  # Timeout como 5s
                
                avg_time = sum(times) / len(times)
                min_time = min(times)
                max_time = max(times)
                
                return {
                    'server': server_name,
                    'server_ip': server_ip,
                    'avg_time': round(avg_time, 2),
                    'min_time': round(min_time, 2),
                    'max_time': round(max_time, 2),
                    'tests': [round(t, 2) for t in times]
                }
            
            # Executar testes em paralelo
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
                futures = [executor.submit(test_dns_server, server) for server in dns_servers]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            # Ordenar por tempo médio
            results.sort(key=lambda x: x['avg_time'])
            
            return {
                'domain': domain,
                'fastest_server': results[0]['server'],
                'fastest_time': results[0]['avg_time'],
                'servers': results,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'error': str(e)}

@app.route('/')
def index():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('index.html', client_ip=client_ip)

@app.route('/dns-lookup')
def dns_lookup_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('dns_lookup.html', client_ip=client_ip)

@app.route('/whois')
def whois_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('whois.html', client_ip=client_ip)

@app.route('/ip-tools')
def ip_tools_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('ip_tools.html', client_ip=client_ip)

@app.route('/subnet-calc')
def subnet_calc_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('subnet_calc.html', client_ip=client_ip)

@app.route('/blog')
def blog():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('blog.html', client_ip=client_ip)

@app.route('/blog/dns')
def blog_dns():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('blog_dns.html', client_ip=client_ip)

@app.route('/blog/subnetting')
def blog_subnetting():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('blog_subnetting.html', client_ip=client_ip)

@app.route('/blog/seguranca')
def blog_security():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('blog_security.html', client_ip=client_ip)

@app.route('/blog/ipv6')
def blog_ipv6():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('blog_ipv6.html', client_ip=client_ip)

@app.route('/dns-propagation')
def dns_propagation_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('dns_propagation.html', client_ip=client_ip)

@app.route('/ssl-checker')
def ssl_checker_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('ssl_checker.html', client_ip=client_ip)

@app.route('/ip-geolocation')
def ip_geolocation_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('ip_geolocation.html', client_ip=client_ip)

@app.route('/dns-speed')
def dns_speed_page():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    return render_template('dns_speed.html', client_ip=client_ip)

# APIs
@app.route('/api/dns/<domain>')
@limiter.limit("5 per minute")
def api_dns_lookup(domain):
    # Validar domínio
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        return jsonify({'error': 'Domínio inválido'})
    
    result = NetworkToolsWeb.dns_lookup(domain)
    return jsonify(result)

@app.route('/api/whois/<domain>')
@limiter.limit("3 per minute")
def api_whois_lookup(domain):
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        return jsonify({'error': 'Domínio inválido'})
    
    result = NetworkToolsWeb.whois_lookup(domain)
    return jsonify(result)

@app.route('/api/ip/<ip>')
@limiter.limit("5 per minute")
def api_ip_info(ip):
    result = NetworkToolsWeb.ip_info(ip)
    return jsonify(result)

@app.route('/api/reverse/<ip>')
@limiter.limit("5 per minute")
def api_reverse_dns(ip):
    result = NetworkToolsWeb.reverse_dns(ip)
    return jsonify(result)

@app.route('/api/subnet/<path:network>')
@limiter.limit("10 per minute")
def api_subnet_calc(network):
    result = NetworkToolsWeb.subnet_calculator(network)
    return jsonify(result)

@app.route('/api/myip')
@limiter.limit("10 per minute")
def api_my_ip():
    client_ip = NetworkToolsWeb.get_client_ip(request)
    try:
        # Tentar determinar se é IPv4 ou IPv6
        ip_obj = ipaddress.ip_address(client_ip)
        ip_info = {
            'ip': client_ip,
            'version': f'IPv{ip_obj.version}',
            'type': 'IPv6' if ip_obj.version == 6 else 'IPv4',
            'is_private': ip_obj.is_private,
            'is_multicast': ip_obj.is_multicast,
            'is_reserved': ip_obj.is_reserved
        }
        return jsonify(ip_info)
    except:
        return jsonify({'ip': client_ip, 'version': 'Unknown'})

@app.route('/api/dns-propagation/<domain>')
@limiter.limit("5 per minute")  # Mais permissivo para fallback
def api_dns_propagation(domain):
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        return jsonify({'error': 'Domínio inválido'})
    
    result = NetworkToolsWeb.dns_propagation(domain)
    return jsonify(result)

@app.route('/api/dns-propagation-full/<domain>')
@limiter.limit("3 per minute")  # Mais restritivo para 50+ servidores
def api_dns_propagation_full(domain):
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        return jsonify({'error': 'Domínio inválido'})
    
    result = NetworkToolsWeb.dns_propagation(domain, use_all_servers=True)
    return jsonify(result)

@app.route('/api/dns-propagation-stream/<domain>')
@limiter.limit("5 per minute")  # Mais permissivo para streaming
def api_dns_propagation_stream(domain):
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        return jsonify({'error': 'Domínio inválido'})
    
    def generate():
        try:
            for data in NetworkToolsWeb.dns_propagation_stream(domain):
                yield data
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
    
    return Response(
        generate(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Access-Control-Allow-Origin': '*'
        }
    )

@app.route('/api/ssl-checker/<domain>')
@limiter.limit("3 per minute")
def api_ssl_checker(domain):
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        return jsonify({'error': 'Domínio inválido'})
    
    result = NetworkToolsWeb.ssl_checker(domain)
    return jsonify(result)

@app.route('/api/ip-geolocation/<ip>')
@limiter.limit("5 per minute")
def api_ip_geolocation(ip):
    result = NetworkToolsWeb.ip_geolocation(ip)
    return jsonify(result)

@app.route('/api/dns-speed/<domain>')
@limiter.limit("3 per minute")
def api_dns_speed(domain):
    if not re.match(r'^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', domain):
        return jsonify({'error': 'Domínio inválido'})
    
    result = NetworkToolsWeb.dns_speed_test(domain)
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8888, debug=True)