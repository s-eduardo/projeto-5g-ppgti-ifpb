# Sistema de Controle em Malha Fechada Baseado em SDN para Garantia de Latência uRLLC em Redes de Transporte 5G

Este repositório contém a implementação de um sistema de controle autônomo em malha fechada (*Closed Loop*) baseado em Redes Definidas por Software (SDN). O projeto visa mitigar o fenômeno de *bufferbloat* e garantir requisitos estritos de latência fim-a-fim (<= 5ms) para tráfegos uRLLC (*Ultra-Reliable Low Latency Communication*) ao coexistirem com tráfegos massivos eMBB (*enhanced Mobile Broadband*) em infraestruturas de transporte 5G.

## 📌 Visão Geral da Arquitetura

O ecossistema opera através de um ciclo de sensoriamento, decisão e atuação:

```text
+------------------+      RTT > 5ms      +---------------------+
| gatilho_qos.sh   | ------------------> |  controlador.py     |
| (Sensoriamento)  |                     |  (Controlador Ryu)  |
+------------------+                     +---------------------+
                                                    |
                                           OFPActionSetQueue(1)
                                                    v
+--------------------------------------------------------------+
| topologia.py (Plano de Dados Mininet - 4 Switches OVS)       |
|  - Queue 0 (eMBB): Best Effort (100 Mbps)                    |
|  - Queue 1 (uRLLC): Fila Prioritária Reserva                 |
+--------------------------------------------------------------+