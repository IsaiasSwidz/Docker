from flask import Flask, request, jsonify
import subprocess
import json
import logging

# Configuração básica de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Caminho para o docker-compose.yml (ajuste se necessário)
COMPOSE_FILE_PATH = "./docker-compose.yml"

@app.route('/webhook', methods=['POST'])
def handle_webhook():
    try:
        data = request.get_json()
        logger.info(f"Webhook recebido: {json.dumps(data, indent=2)}")

        # Verifica se o alerta é o desejado (opcional, mas recomendado)
        if data and 'alerts' in data:
            for alert in data['alerts']:
                if alert.get('labels', {}).get('alertname') == 'HighContainerCPUUsage':
                    logger.info("Alerta HighContainerCPUUsage recebido. Iniciando scale-out...")
                    # Comando para iniciar um segundo contêiner idêntico
                    # Suponha que você tenha um serviço chamado 'app-teste-scale' no seu docker-compose.yml
                    # Ou você pode usar docker run diretamente
                    # Exemplo com docker-compose, assumindo um segundo serviço ou scale:
                    # subprocess.run(["docker-compose", "-f", COMPOSE_FILE_PATH, "up", "-d", "app-teste-scale"], check=True)

                    # Alternativa: Usar docker run para iniciar um contêiner idêntico com nome diferente
                    # ATENÇÃO: O nome e imagem devem ser exatamente os mesmos do serviço 'app-teste' no docker-compose.yml
                    scale_cmd = [
                        "docker", "run", "-d",
                        "--name", "app-teste-scale-out", # Nome único para o novo contêiner
                        "-p", "8082:80", # Mapeia uma porta diferente para evitar conflitos
                        "vishnunair/docker-whale" # Imagem idêntica
                    ]
                    result = subprocess.run(scale_cmd, capture_output=True, text=True)
                    if result.returncode == 0:
                         logger.info("Novo contêiner iniciado com sucesso!")
                         return jsonify({"status": "success", "message": "Scale-out realizado."}), 200
                    else:
                         logger.error(f"Erro ao iniciar novo contêiner: {result.stderr}")
                         return jsonify({"status": "error", "message": f"Erro: {result.stderr}"}), 500

        # Se não for o alerta específico ou se não houver alertas, responde OK
        return jsonify({"status": "received", "message": "Webhook recebido, mas alerta não é HighContainerCPUUsage ou não foi encontrado."}), 200

    except Exception as e:
        logger.error(f"Erro no webhook: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    # Escuta na porta 5000 do host
    app.run(host='0.0.0.0', port=5000, debug=False) # debug=False em produção