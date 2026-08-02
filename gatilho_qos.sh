#!/bin/bash
# Arquivo: gatilho_qos.sh
# Permissão necessária: chmod +x gatilho_qos.sh

echo "--------------------------------------------------------"
echo "Monitoramento Scapy: Latência superior a 5ms detectada!"
echo "Iniciando processo de atuação em Malha Fechada..."
echo "--------------------------------------------------------"

curl -X POST http://127.0.0.1:8080/qos/trigger

echo -e "\nComando de redirecionamento para QoS de baixa latência enviado com sucesso."