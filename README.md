# IPShow - Ferramentas de Rede Online

🌐 **IPShow** é uma plataforma educativa gratuita com ferramentas de rede online para administradores, desenvolvedores e curiosos sobre tecnologia.

## 🚀 Funcionalidades

### 🔍 DNS & Domínios
- **DNS Lookup** - Consulte registros DNS (A, AAAA, MX, NS, TXT)
- **DNS Propagação** - Verifique propagação global em 54+ servidores DNS
- **DNS Speed Test** - Compare velocidade de resolução DNS
- **WHOIS** - Informações de registro de domínios

### 🌐 IP & Rede
- **IP Tools** - Análise de endereços IP e DNS reverso
- **Geolocalização IP** - Localização geográfica de IPs
- **Calculadora IP** - Subnetting e cálculos de rede

### 🔒 Segurança
- **SSL Checker** - Verificação de certificados SSL/TLS

### 📚 Blog Educativo
- Artigos sobre DNS, Subnetting, Segurança e IPv6
- Conteúdo didático e prático

## 🛠️ Tecnologias

- **Backend**: Python Flask
- **Frontend**: Bootstrap 5, JavaScript
- **DNS**: dnspython
- **Rate Limiting**: Flask-Limiter
- **WHOIS**: python-whois

## 📦 Instalação

### Pré-requisitos
- Python 3.8+
- pip

### Configuração Local

1. **Clone o repositório**
```bash
git clone https://github.com/seu-usuario/ipshow.git
cd ipshow
```

2. **Crie um ambiente virtual**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

3. **Instale as dependências**
```bash
pip install -r requirements.txt
```

4. **Execute a aplicação**
```bash
cd web_app
python app.py
```

5. **Acesse no navegador**
```
http://localhost:8888
```

## 🐳 Docker

### Docker Compose (Recomendado)
```bash
docker-compose up -d
```

### Docker Manual
```bash
# Build
docker build -t ipshow .

# Run
docker run -d -p 8888:8888 --name ipshow ipshow
```

## 🌍 Deploy em Produção

### Variáveis de Ambiente
```bash
export FLASK_ENV=production
export FLASK_DEBUG=False
```

### Nginx + Gunicorn (Recomendado)
```bash
# Instalar gunicorn
pip install gunicorn

# Executar com gunicorn
gunicorn -w 4 -b 0.0.0.0:8888 web_app.app:app
```

## 📊 Monitoramento

A aplicação inclui:
- Rate limiting para proteção
- Logs de acesso
- Métricas de performance
- Health checks

## 🤝 AdSense Friendly

- ✅ Apenas ferramentas passivas
- ✅ Conteúdo educativo
- ✅ Sem ferramentas de scan/pentest
- ✅ Rate limiting implementado
- ✅ Logs de auditoria

## 🔧 Configuração Avançada

### Rate Limiting
Configurado no Flask-Limiter:
- DNS tools: 5 req/min
- Outras ferramentas: 10 req/min

### DNS Servers
Lista de 54+ servidores DNS testados globalmente:
- Google, Cloudflare, OpenDNS, Quad9
- Servidores regionais (US, Europa, Ásia, Brasil)
- Provedores alternativos e de privacidade

## 📝 Licença

Este projeto é open source e está disponível sob a [Licença MIT](LICENSE).

## 🌟 Contribuindo

1. Fork o projeto
2. Crie sua feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📞 Suporte

- 🐛 **Issues**: [GitHub Issues](https://github.com/seu-usuario/ipshow/issues)
- 💬 **Discussões**: [GitHub Discussions](https://github.com/seu-usuario/ipshow/discussions)

## 🎯 Roadmap

- [ ] Implementar ISP Information
- [ ] Implementar IP to ASN
- [ ] Cache Redis para DNS queries
- [ ] API REST completa
- [ ] Dashboard administrativo
- [ ] Métricas avançadas

---

**IPShow** - Mostre sua rede ao mundo! 🌐