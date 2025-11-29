#!/usr/bin/env python3
"""
Sistema de Monitoramento de Recursos
Monitora CPU, memória, disco e top processos, enviando alertas por email
"""

import psutil
import json
import smtplib
import logging
import os
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import time

# Carregar variáveis de ambiente do .env
load_dotenv('config/.env')

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/monitor.log'),
        logging.StreamHandler()
    ]
)

def load_config():
    """Carrega configurações do arquivo JSON"""
    try:
        with open('config/config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error("Arquivo config.json não encontrado!")
        raise
    except json.JSONDecodeError:
        logging.error("Erro ao ler config.json - JSON inválido")
        raise

def get_top_processes_by_cpu(count=5):
    """Retorna os top N processos por uso de CPU"""
    processes = []
    
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'username']):
        try:
            # Coletar informações do processo
            pinfo = proc.info
            processes.append({
                'pid': pinfo['pid'],
                'name': pinfo['name'],
                'cpu_percent': pinfo['cpu_percent'],
                'username': pinfo['username']
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    
    # Ordenar por CPU (decrescente) e pegar top N
    top_processes = sorted(processes, key=lambda x: x['cpu_percent'] or 0, reverse=True)[:count]
    
    return top_processes

def get_top_processes_by_memory(count=5):
    """Retorna os top N processos por uso de memória"""
    processes = []
    
    for proc in psutil.process_iter(['pid', 'name', 'memory_percent', 'memory_info', 'username']):
        try:
            pinfo = proc.info
            processes.append({
                'pid': pinfo['pid'],
                'name': pinfo['name'],
                'memory_percent': pinfo['memory_percent'],
                'memory_mb': pinfo['memory_info'].rss / (1024 * 1024),  # Converter para MB
                'username': pinfo['username']
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    
    # Ordenar por memória (decrescente) e pegar top N
    top_processes = sorted(processes, key=lambda x: x['memory_percent'] or 0, reverse=True)[:count]
    
    return top_processes

def get_system_metrics(config):
    """Coleta métricas do sistema incluindo top processos"""
    top_count = config['monitoring'].get('top_processes_count', 5)

    metrics = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'hostname': socket.gethostname(),
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory': psutil.virtual_memory(),
        'disk': psutil.disk_usage('/'),
        'top_cpu_processes': get_top_processes_by_cpu(top_count),
        'top_memory_processes': get_top_processes_by_memory(top_count)
    }

    logging.info(f"[{metrics['hostname']}] Métricas coletadas: CPU={metrics['cpu_percent']}%, "
                 f"MEM={metrics['memory'].percent}%, "
                 f"DISK={metrics['disk'].percent}%")

    return metrics

def format_process_table_html(processes, metric_type='cpu'):
    """Formata lista de processos como tabela HTML"""
    if not processes:
        return "<p>Nenhum processo encontrado</p>"
    
    html = "<table border='1' cellpadding='5' cellspacing='0' style='border-collapse: collapse; width: 100%;'>"
    html += "<thead><tr style='background-color: #f0f0f0;'>"
    
    if metric_type == 'cpu':
        html += "<th>PID</th><th>Nome do Processo</th><th>Usuário</th><th>CPU %</th>"
    else:  # memory
        html += "<th>PID</th><th>Nome do Processo</th><th>Usuário</th><th>Memória %</th><th>Memória (MB)</th>"
    
    html += "</tr></thead><tbody>"
    
    for proc in processes:
        html += "<tr>"
        html += f"<td>{proc['pid']}</td>"
        html += f"<td>{proc['name']}</td>"
        html += f"<td>{proc['username']}</td>"
        
        if metric_type == 'cpu':
            cpu = proc['cpu_percent'] or 0
            html += f"<td style='text-align: right;'>{cpu:.1f}%</td>"
        else:  # memory
            mem_percent = proc['memory_percent'] or 0
            mem_mb = proc['memory_mb']
            html += f"<td style='text-align: right;'>{mem_percent:.1f}%</td>"
            html += f"<td style='text-align: right;'>{mem_mb:.1f} MB</td>"
        
        html += "</tr>"
    
    html += "</tbody></table>"
    return html

def format_process_table_text(processes, metric_type='cpu'):
    """Formata lista de processos como texto para logs"""
    if not processes:
        return "Nenhum processo encontrado"
    
    lines = []
    
    if metric_type == 'cpu':
        lines.append(f"{'PID':<8} {'Processo':<25} {'Usuário':<15} {'CPU %':>8}")
        lines.append("-" * 65)
        for proc in processes:
            cpu = proc['cpu_percent'] or 0
            lines.append(f"{proc['pid']:<8} {proc['name']:<25} {proc['username']:<15} {cpu:>7.1f}%")
    else:  # memory
        lines.append(f"{'PID':<8} {'Processo':<25} {'Usuário':<15} {'MEM %':>8} {'MEM (MB)':>10}")
        lines.append("-" * 75)
        for proc in processes:
            mem_percent = proc['memory_percent'] or 0
            mem_mb = proc['memory_mb']
            lines.append(f"{proc['pid']:<8} {proc['name']:<25} {proc['username']:<15} {mem_percent:>7.1f}% {mem_mb:>9.1f}")
    
    return "\n".join(lines)

def check_thresholds(metrics, thresholds):
    """Verifica se algum limite foi ultrapassado"""
    alerts = []
    
    if metrics['cpu_percent'] > thresholds['cpu_percent']:
        alerts.append(f"⚠️ CPU: {metrics['cpu_percent']}% (limite: {thresholds['cpu_percent']}%)")
    
    if metrics['memory'].percent > thresholds['memory_percent']:
        alerts.append(f"⚠️ Memória: {metrics['memory'].percent}% (limite: {thresholds['memory_percent']}%)")
    
    if metrics['disk'].percent > thresholds['disk_percent']:
        alerts.append(f"⚠️ Disco: {metrics['disk'].percent}% (limite: {thresholds['disk_percent']}%)")
    
    return alerts

def send_email_alert(alerts, metrics):
    """Envia email com alertas"""
    if not alerts:
        return
    
    # Carregar configurações de email do .env
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    sender_email = os.getenv('SENDER_EMAIL')
    sender_password = os.getenv('SENDER_PASSWORD')
    recipient_email = os.getenv('RECIPIENT_EMAIL')
    
    # Validar variáveis de ambiente
    if not all([smtp_server, sender_email, sender_password, recipient_email]):
        logging.error("Variáveis de email não configuradas no .env!")
        return
    
    # Criar mensagem
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = f"🚨 Alerta de Monitoramento - {metrics['hostname']} - {metrics['timestamp']}"

    # Corpo do email
    body = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            h2 {{ color: #d9534f; }}
            h3 {{ color: #5bc0de; margin-top: 20px; }}
            .alert {{ background-color: #fcf8e3; padding: 10px; border-left: 4px solid #f0ad4e; margin: 10px 0; }}
            .metric {{ background-color: #f5f5f5; padding: 10px; margin: 5px 0; }}
            .hostname {{ background-color: #e3f2fd; padding: 10px; margin: 10px 0; border-left: 4px solid #2196f3; }}
            table {{ margin: 10px 0; font-size: 12px; }}
            th {{ background-color: #5bc0de; color: white; }}
        </style>
    </head>
    <body>
        <h2>🚨 Alertas de Monitoramento de Recursos</h2>
        <div class="hostname">
            <p><strong>🖥️ Hostname:</strong> {metrics['hostname']}</p>
            <p><strong>📅 Data/Hora:</strong> {metrics['timestamp']}</p>
        </div>
        
        <h3>Alertas Críticos:</h3>
        <div class="alert">
            <ul>
                {''.join([f'<li><strong>{alert}</strong></li>' for alert in alerts])}
            </ul>
        </div>
        
        <h3>Status Atual do Sistema:</h3>
        <div class="metric">
            <ul>
                <li><strong>CPU:</strong> {metrics['cpu_percent']}%</li>
                <li><strong>Memória:</strong> {metrics['memory'].percent:.1f}% 
                    ({metrics['memory'].used / (1024**3):.2f} GB usado de {metrics['memory'].total / (1024**3):.2f} GB)</li>
                <li><strong>Disco:</strong> {metrics['disk'].percent:.1f}% 
                    ({metrics['disk'].used / (1024**3):.2f} GB usado de {metrics['disk'].total / (1024**3):.2f} GB)</li>
            </ul>
        </div>
        
        <h3>🔥 Top 5 Processos por CPU:</h3>
        {format_process_table_html(metrics['top_cpu_processes'], 'cpu')}
        
        <h3>💾 Top 5 Processos por Memória:</h3>
        {format_process_table_html(metrics['top_memory_processes'], 'memory')}
        
        <hr>
        <p style="color: #777; font-size: 12px;">
            <em>Este é um alerta automático do sistema de monitoramento.</em><br>
            <em>Ambiente: {os.getenv('ENVIRONMENT', 'production')}</em>
        </p>
    </body>
    </html>
    """
    
    msg.attach(MIMEText(body, 'html'))
    
    try:
        # Conectar ao servidor SMTP
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        
        logging.info(f"✅ Email de alerta enviado com sucesso! {len(alerts)} alerta(s)")
    
    except Exception as e:
        logging.error(f"❌ Erro ao enviar email: {str(e)}")

def log_process_info(metrics):
    """Registra informações de processos nos logs"""
    logging.info("\n" + "="*80)
    logging.info("TOP 5 PROCESSOS POR CPU:")
    logging.info(format_process_table_text(metrics['top_cpu_processes'], 'cpu'))
    logging.info("\n" + "="*80)
    logging.info("TOP 5 PROCESSOS POR MEMÓRIA:")
    logging.info(format_process_table_text(metrics['top_memory_processes'], 'memory'))
    logging.info("="*80)

def main():
    """Função principal"""
    hostname = socket.gethostname()
    logging.info("="*80)
    logging.info("=== Sistema de Monitoramento Iniciado ===")
    logging.info(f"=== Hostname: {hostname} ===")
    logging.info(f"=== Ambiente: {os.getenv('ENVIRONMENT', 'production')} ===")
    logging.info("="*80)
    
    # Carregar configurações
    config = load_config()
    thresholds = config['thresholds']
    
    logging.info(f"Thresholds configurados: CPU={thresholds['cpu_percent']}%, "
                 f"MEM={thresholds['memory_percent']}%, "
                 f"DISK={thresholds['disk_percent']}%")
    
    # Loop de monitoramento
    try:
        while True:
            # Coletar métricas
            metrics = get_system_metrics(config)
            
            # Registrar top processos nos logs
            log_process_info(metrics)
            
            # Verificar thresholds
            alerts = check_thresholds(metrics, thresholds)
            
            # Enviar alertas se necessário
            if alerts:
                logging.warning(f"⚠️  ALERTAS DETECTADOS: {len(alerts)}")
                send_email_alert(alerts, metrics)
            else:
                logging.info("✅ Todos os recursos dentro dos limites normais")
            
            # Aguardar próximo check
            interval = config['monitoring']['check_interval_seconds']
            logging.info(f"⏰ Aguardando {interval} segundos para próxima verificação...")
            logging.info("-"*80 + "\n")
            time.sleep(interval)
    
    except KeyboardInterrupt:
        logging.info("\n" + "="*80)
        logging.info("=== Monitoramento finalizado pelo usuário ===")
        logging.info("="*80)
    except Exception as e:
        logging.error(f"❌ Erro inesperado: {str(e)}")
        raise

if __name__ == "__main__":
    main()