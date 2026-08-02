# Sistema de Controle em Malha Fechada Baseado em SDN para Garantia de Latência uRLLC em Redes de Transporte 5G

Este repositório apresenta a implementação de um sistema de controle autônomo em **malha fechada (Closed Loop)** baseado em **Redes Definidas por Software (Software Defined Networking - SDN)** para mitigação de degradações de qualidade de serviço em redes de transporte 5G.

O trabalho foi desenvolvido como parte das atividades da disciplina de **Redes de Computadores** do Programa de Pós-Graduação em Tecnologias da Informação (**PPGTI**) do Instituto Federal da Paraíba (**IFPB**), explorando mecanismos de gerenciamento dinâmico de QoS através do protocolo **OpenFlow 1.3**, do controlador **Ryu**, do emulador **Mininet** e do **Open vSwitch (OVS)**.

O principal objetivo consiste em demonstrar que aplicações SDN podem detectar automaticamente degradações de desempenho da rede e reagir em tempo real, priorizando fluxos críticos do serviço **uRLLC (Ultra-Reliable Low Latency Communication)** quando coexistem com aplicações **eMBB (enhanced Mobile Broadband)** responsáveis por elevada utilização de banda.

---

# 📖 Contexto

As redes móveis de quinta geração (5G) introduzem requisitos extremamente rigorosos para diferentes categorias de serviços.

Entre essas categorias destacam-se:

- **eMBB (enhanced Mobile Broadband)**, destinado a aplicações que demandam alta largura de banda, como streaming em alta resolução e transferência massiva de dados.

- **uRLLC (Ultra-Reliable Low Latency Communication)**, voltado para aplicações críticas que exigem atrasos extremamente reduzidos e elevada confiabilidade, tais como:
  - veículos autônomos;
  - automação industrial;
  - telemedicina;
  - controle remoto de equipamentos;
  - sistemas de missão crítica.

Quando ambos os serviços compartilham a mesma infraestrutura física de transporte, é comum que o tráfego eMBB provoque congestionamentos e aumento do atraso fim-a-fim (RTT), comprometendo diretamente os requisitos temporais do tráfego uRLLC.

Nesse cenário, mecanismos tradicionais de configuração estática de QoS tornam-se insuficientes, motivando o emprego de arquiteturas SDN capazes de reconfigurar dinamicamente a rede conforme o estado operacional observado.

---

# 🎯 Objetivo

Desenvolver uma arquitetura SDN em malha fechada capaz de:

- monitorar continuamente o atraso da rede;
- detectar automaticamente violações de QoS;
- tomar decisões sem intervenção humana;
- reconfigurar dinamicamente as filas de QoS;
- priorizar fluxos críticos uRLLC;
- reduzir o impacto causado pelo tráfego concorrente eMBB.

Toda a arquitetura foi implementada utilizando exclusivamente ferramentas de código aberto.

---

# 🏛 Arquitetura Geral

O sistema implementa uma arquitetura composta por três componentes principais:

1. **Plano de Dados**
   - Emulado através do Mininet.
   - Composto por switches Open vSwitch.
   - Responsável pelo encaminhamento dos pacotes.

2. **Plano de Controle**
   - Implementado utilizando o controlador SDN Ryu.
   - Recebe eventos do sistema.
   - Instala regras OpenFlow dinamicamente.

3. **Plano de Gerenciamento**
   - Responsável pelo monitoramento do RTT.
   - Detecta degradações.
   - Aciona automaticamente o controlador.

Esses três componentes implementam um ciclo completo de sensoriamento, decisão e atuação característico de arquiteturas Closed Loop.

---

# 📌 Visão Geral da Arquitetura

```text
                     +-----------------------------------+
                     |      Monitoramento (RTT)          |
                     |      gatilho_qos.sh               |
                     +----------------+------------------+
                                      |
                               RTT > 5 ms
                                      |
                                      ▼
                     +-----------------------------------+
                     |        Controlador SDN            |
                     |        controlador.py (Ryu)       |
                     +----------------+------------------+
                                      |
                          OFPFlowMod + SetQueue(1)
                                      |
                                      ▼
        +-----------------------------------------------------------+
        |                   Plano de Dados                          |
        |                                                           |
        |            Mininet + Open vSwitch (OVS)                   |
        |                                                           |
        |  Queue 0 → eMBB (100 Mbps)                                |
        |  Queue 1 → uRLLC (Prioritária)                            |
        +-----------------------------------------------------------+
                                      |
                                      ▼
                         Tráfego uRLLC Priorizado
```

---

# ⚙ Funcionamento da Malha Fechada

A arquitetura implementada segue o paradigma clássico de sistemas de controle em malha fechada.

O funcionamento ocorre em cinco etapas principais:

1. O tráfego eMBB satura o enlace.

2. O script de monitoramento mede continuamente o RTT da rede.

3. Caso seja detectado um atraso superior a **5 ms**, considera-se que ocorreu degradação da QoS.

4. O script envia automaticamente uma requisição REST ao controlador SDN.

5. O controlador instala novas regras OpenFlow que passam a encaminhar o fluxo uRLLC para uma fila prioritária.

Todo esse processo ocorre automaticamente, sem necessidade de intervenção do operador da rede.

---