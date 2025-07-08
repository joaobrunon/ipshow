# Guia de Deploy - IPShow

## 🚀 Deploy em Produção

### 1. Servidor VPS/Cloud

#### Requisitos Mínimos
- 1 vCPU
- 1GB RAM
- 20GB Storage
- Ubuntu 20.04+ / Debian 11+

#### Configuração Inicial
```bash
# Atualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

#### Deploy com Docker
```bash
# Clone do repositório
git clone https://github.com/seu-usuario/ipshow.git
cd ipshow

# Deploy simples
docker-compose up -d

# Deploy com Nginx (produção)
docker-compose --profile production up -d
```

### 2. Cloudflare + SSL

#### Configuração DNS
```
A    ipshow.com.br    → SEU_IP_SERVIDOR
A    www              → SEU_IP_SERVIDOR
```

#### SSL Automático
- Cloudflare SSL/TLS: "Full (strict)"
- Edge Certificates: Ativado
- Always Use HTTPS: Ativado

### 3. Otimizações de Performance

#### Nginx Configuration
```nginx
upstream ipshow {
    server 127.0.0.1:8888;
}

server {
    listen 80;
    server_name ipshow.com.br www.ipshow.com.br;
    
    location / {
        proxy_pass http://ipshow;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Cache estático
        location ~* \.(css|js|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
}
```

#### Rate Limiting Avançado
```python
# Em app.py
RATELIMIT_STORAGE_URL = "redis://localhost:6379"
```

### 4. Monitoramento

#### Health Checks
```bash
# Endpoint de saúde
curl http://localhost:8888/health

# Monitoramento com cron
*/5 * * * * curl -f http://localhost:8888/health || systemctl restart docker-compose
```

#### Logs
```bash
# Logs da aplicação
docker-compose logs -f ipshow

# Logs do Nginx
docker-compose logs -f nginx
```

### 5. Backup

#### Scripts de Backup
```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
tar -czf "ipshow_backup_$DATE.tar.gz" \
    docker-compose.yml \
    nginx.conf \
    ssl/ \
    logs/

# Upload para S3/Google Cloud
aws s3 cp "ipshow_backup_$DATE.tar.gz" s3://seus-backups/
```

### 6. Atualizações

#### Zero Downtime Deploy
```bash
# Pull nova versão
git pull origin main

# Build nova imagem
docker-compose build --no-cache

# Deploy gradual
docker-compose up -d --no-deps ipshow

# Verificar saúde
curl http://localhost:8888/health
```

### 7. Segurança

#### Firewall
```bash
# UFW
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

#### Fail2Ban
```bash
sudo apt install fail2ban

# /etc/fail2ban/jail.local
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[nginx-http-auth]
enabled = true
```

### 8. Google AdSense

#### Checklist de Aprovação
- ✅ Domínio próprio (ipshow.com.br)
- ✅ SSL/HTTPS configurado
- ✅ Política de Privacidade
- ✅ Termos de Uso
- ✅ Conteúdo original e educativo
- ✅ Design responsivo
- ✅ Navegação clara
- ✅ Tempo de carregamento < 3s

#### Otimizações AdSense
```html
<!-- No <head> -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXX"></script>

<!-- Blocos de anúncio -->
<ins class="adsbygoogle"
     style="display:block"
     data-ad-client="ca-pub-XXXXXX"
     data-ad-slot="XXXXXX"
     data-ad-format="auto"></ins>
<script>
     (adsbygoogle = window.adsbygoogle || []).push({});
</script>
```

### 9. Métricas e Analytics

#### Google Analytics 4
```html
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXX');
</script>
```

### 10. Troubleshooting

#### Problemas Comuns
```bash
# Container não inicia
docker-compose logs ipshow

# Porta ocupada
sudo netstat -tlnp | grep 8888
sudo kill -9 PID

# DNS não resolve
dig @8.8.8.8 google.com
nslookup google.com 1.1.1.1

# SSL issues
openssl s_client -connect ipshow.com.br:443
```