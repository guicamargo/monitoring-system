# 🖥️ Sistema de Monitoramento de Recursos com Alertas

Sistema automatizado de monitoramento de recursos (CPU, memória, disco) e top processos com envio de alertas por email quando limites são ultrapassados.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

## 📋 Índice

- [Sobre](#sobre)
- [Funcionalidades](#funcionalidades)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Uso](#uso)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Troubleshooting](#troubleshooting)

## 🎯 Sobre

Este projeto foi desenvolvido como parte do meu portfólio DevOps/SRE, demonstrando habilidades em:
- Automação com Python
- Monitoramento de sistemas Linux
- Alertas proativos
- Gestão segura de credenciais com .env
- Análise de processos e performance

**Cenário Real:** Empresas precisam monitorar servidores 24/7 para detectar problemas antes que afetem usuários. Este sistema oferece uma solução simples e eficaz para monitoramento básico com visibilidade de processos.

## ✨ Funcionalidades

### Monitoramento de Recursos
- ✅ **CPU** - Percentual de uso em tempo real
- ✅ **Memória RAM** - Uso, disponível, total
- ✅ **Disco** - Espaço usado e livre

### Análise de Processos
- 🔥 **Top 5 Processos por CPU** - Identifica processos consumindo mais CPU
- 💾 **Top 5 Processos por Memória** - Identifica processos consumindo mais RAM
- 📊 Informações incluem: PID, Nome, Usuário, % de uso

### Alertas e Segurança
- ✅ Thresholds configuráveis por recurso
- ✅ Alertas por email com formatação HTML rica
- ✅ Tabelas formatadas de top processos nos alertas
- ✅ Credenciais isoladas em arquivo .env
- ✅ Logging estruturado com níveis (INFO, WARNING, ERROR)

### Automação
- ✅ Execução contínua ou via cron
- ✅ Configuração externa via JSON + .env
- ✅ Tratamento robusto de erros

## 📦 Pré-requisitos

- Python 3.8 ou superior
- Sistema operacional Linux (testado em Ubuntu 22.04)
- Conta Gmail com "Senhas de app" habilitada
- Acesso sudo para configuração de cron (opcional)

## 🚀 Instalação

### 1. Clonar o repositório

```bash
git clone https://github.com/seu-usuario/monitoring-system.git
cd monitoring-system
```

### 2. Criar ambiente virtual

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Criar estrutura de diretórios

```bash
mkdir -p logs config
```

## ⚙️ Configuração

### 1. Configurar Gmail para envio de emails

**Importante:** Para segurança, o Gmail não permite usar sua senha normal. Você precisa gerar uma "Senha de app".

#### Passos:
1. Acesse: https://myaccount.google.com/security
2. Ative "Verificação em duas etapas" (se ainda não estiver ativo)
3. Vá em "Senhas de app"
4. Selecione "Outro (nome personalizado)" e digite "Monitoring System"
5. Clique em "Gerar"
6. **Copie a senha gerada** (16 caracteres)

### 2. Criar arquivo .env

```bash
# Copiar template
cp config/.env.example config/.env

# Editar com suas credenciais
nano config/.env
```

**config/.env:**
```bash
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=seu-email@gmail.com
SENDER_PASSWORD=xxxx xxxx xxxx xxxx  # Cole aqui a senha de 16 caracteres
RECIPIENT_EMAIL=destinatario@email.com

# Environment
ENVIRONMENT=development
```

⚠️ **IMPORTANTE:** O arquivo `.env` **NUNCA** deve ser commitado no Git! Ele está no `.gitignore`.

### 3. Configurar thresholds (opcional)

Edite `config/config.json` para ajustar os limites:

```json
{
  "thresholds": {
    "cpu_percent": 80,      // Alerta se CPU > 80%
    "memory_percent": 85,   // Alerta se Memória > 85%
    "disk_percent": 90      // Alerta se Disco > 90%
  },
  "monitoring": {
    "check_interval_seconds": 60,  // Verificar a cada 60 segundos
    "log_file": "logs/monitor.log",
    "top_processes_count": 5       // Quantidade de processos no top
  }
}
```

## 🎮 Uso

### Execução Manual

```bash
# Ativar ambiente virtual
source venv/bin/activate

# Executar monitoramento
python monitor.py
```

### Saída Esperada

```
================================================================================
=== Sistema de Monitoramento Iniciado ===
=== Ambiente: development ===
================================================================================
Thresholds configurados: CPU=80%, MEM=85%, DISK=90%
Métricas coletadas: CPU=25.5%, MEM=62.3%, DISK=45.8%

================================================================================
TOP 5 PROCESSOS POR CPU:
PID      Processo                  Usuário         CPU %
-----------------------------------------------------------------
1234     python3                   jamal           45.2%
5678     chrome                    jamal           12.8%
9012     code                      jamal            8.3%
3456     firefox                   jamal            4.1%
7890     systemd                   root             1.2%

================================================================================
TOP 5 PROCESSOS POR MEMÓRIA:
PID      Processo                  Usuário         MEM %   MEM (MB)
---------------------------------------------------------------------------
5678     chrome                    jamal           15.8%    2547.3
1234     python3                   jamal           12.3%    1982.1
9012     code                      jamal            8.7%    1401.5
3456     firefox                   jamal            6.2%     998.4
7890     mysql                     mysql            3.1%     499.2
================================================================================
✅ Todos os recursos dentro dos limites normais
⏰ Aguardando 60 segundos para próxima verificação...
```

### Testar Alertas

Para forçar um alerta, temporariamente ajuste os thresholds:

```json
{
  "thresholds": {
    "cpu_percent": 5,
    "memory_percent": 10,
    "disk_percent": 10
  }
}
```

Execute e você receberá um email completo com:
- ⚠️ Alertas críticos
- 📊 Status atual do sistema
- 🔥 Top 5 processos por CPU
- 💾 Top 5 processos por memória

## 📁 Estrutura do Projeto

```
monitoring-system/
│
├── monitor.py              # Script principal de monitoramento
├── requirements.txt        # Dependências Python
├── README.md              # Esta documentação
├── .gitignore             # Arquivos ignorados pelo Git
│
├── config/
│   ├── .env               # Credenciais (NÃO commitado) ⚠️
│   ├── .env.example       # Template de .env
│   ├── config.json        # Configurações não-sensíveis
│   └── config.example.json # Template de config
│
└── logs/
    └── monitor.log        # Logs do sistema
```

## 🔒 Segurança

### Por que usar .env?

**Antes (INSEGURO):**
```json
{
  "email": {
    "password": "minha-senha-123"  // ❌ Vai pro Git!
  }
}
```

**Depois (SEGURO):**
```bash
# config/.env (não vai pro Git)
SENDER_PASSWORD=senha-de-app-aqui
```

**Vantagens:**
- ✅ Credenciais separadas do código
- ✅ `.env` no `.gitignore` = nunca vai pro repositório
- ✅ Fácil trocar entre dev/staging/prod
- ✅ Padrão da indústria (12-Factor Apps)

### Checklist de Segurança

- [ ] Arquivo `.env` está no `.gitignore`
- [ ] Usando "Senha de app" do Gmail (não senha normal)
- [ ] `.env` nunca foi commitado (verificar histórico Git)
- [ ] Compartilhar apenas `.env.example` (sem credenciais)

## 🔧 Troubleshooting

### Problema: Variáveis de ambiente não carregadas

**Sintoma:**
```
ERROR - Variáveis de email não configuradas no .env!
```

**Solução:**
```bash
# Verificar se .env existe
ls -la config/.env

# Verificar conteúdo (sem mostrar senhas!)
cat config/.env | grep SENDER_EMAIL

# Recriar se necessário
cp config/.env.example config/.env
nano config/.env
```

### Problema: Erro ao enviar email

**Sintoma:**
```
ERROR - Erro ao enviar email: (535, b'5.7.8 Username and Password not accepted')
```

**Solução:**
- Verifique se você está usando uma "Senha de app" (16 caracteres)
- Confirme que a verificação em duas etapas está ativada
- Gere uma nova senha de app se necessário
- Certifique-se que `SENDER_EMAIL` e `SENDER_PASSWORD` estão corretos no `.env`

### Problema: Processos não aparecem

**Sintoma:** Top processos vazios ou incompletos

**Solução:**
```bash
# Executar com permissões adequadas
sudo python monitor.py

# Ou ajustar permissões (menos recomendado)
```

### Problema: "No module named 'dotenv'"

**Sintoma:**
```
ModuleNotFoundError: No module named 'dotenv'
```

**Solução:**
```bash
source venv/bin/activate
pip install python-dotenv
```

## 📊 Exemplo de Email de Alerta

Quando limites são ultrapassados, você recebe um email rico em HTML:

---

**Assunto:** 🚨 Alerta de Monitoramento - 2024-11-28 10:35:12

### 🚨 Alertas Críticos:
- ⚠️ **CPU: 87.5%** (limite: 80%)
- ⚠️ **Memória: 91.2%** (limite: 85%)

### Status Atual do Sistema:
- **CPU:** 87.5%
- **Memória:** 91.2% (14.59 GB usado de 16.00 GB)
- **Disco:** 67.8% (135.60 GB usado de 200.00 GB)

### 🔥 Top 5 Processos por CPU:
| PID  | Processo | Usuário | CPU % |
|------|----------|---------|-------|
| 1234 | python3  | jamal   | 45.2% |
| 5678 | chrome   | jamal   | 12.8% |
| 9012 | code     | jamal   | 8.3%  |

### 💾 Top 5 Processos por Memória:
| PID  | Processo | Usuário | Mem % | Mem (MB) |
|------|----------|---------|-------|----------|
| 5678 | chrome   | jamal   | 15.8% | 2547.3   |
| 1234 | python3  | jamal   | 12.3% | 1982.1   |

---

## 🚀 Melhorias Futuras

- [ ] Dashboard web com Flask
- [ ] Histórico de métricas com SQLite/PostgreSQL
- [ ] Gráficos de tendência com matplotlib
- [ ] Alertas por Slack/Discord
- [ ] Monitoramento de rede (bandwidth, conexões)
- [ ] Detecção de anomalias com ML
- [ ] Suporte para múltiplos servidores
- [ ] Integração com Prometheus/Grafana

## 🎓 Conceitos DevOps Aplicados

- ✅ **Observabilidade** - Métricas e visibilidade de processos
- ✅ **Alertas Proativos** - Notificação antes de problemas críticos
- ✅ **Security Best Practices** - Credenciais em .env
- ✅ **Configuration as Code** - JSON + .env versionados
- ✅ **Logging Estruturado** - Rastreabilidade de eventos
- ✅ **Error Handling** - Tratamento robusto de falhas
- ✅ **Documentation** - README completo e profissional

## 📝 Licença

Este projeto está sob a licença MIT.

## 👤 Autor

- GitHub: [@guicamargo](https://github.com/guicamargo)
---

**⭐ Se este projeto foi útil, considere dar uma estrela no GitHub!**