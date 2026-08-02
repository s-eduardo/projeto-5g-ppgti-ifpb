# 🚀 Como Executar o Projeto

## Pré-requisitos

Antes de executar o experimento, certifique-se de possuir os seguintes componentes instalados (Ubuntu 20.04 LTS ou superior recomendado):

- Python 3
- Mininet
- Open vSwitch (OVS)
- Ryu SDN Framework
- iperf3
- curl

---

## Estrutura do Projeto

```text
.
├── controlador.py
├── topologia.py
├── gatilho_qos.sh
└── README.md
```

---

## Passo 1 — Iniciar o Controlador SDN

Abra um terminal e execute:

```bash
ryu-manager controlador.py
```

O controlador Ryu iniciará um servidor REST na porta **8080**, responsável por receber as requisições de reconfiguração da QoS.

---

## Passo 2 — Inicializar a Topologia

Em um novo terminal, execute:

```bash
sudo python3 topologia.py
```

Esse comando irá:

- criar a topologia Mininet;
- instanciar os switches Open vSwitch;
- configurar as filas HTB;
- conectar os switches ao controlador Ryu.

---

## Passo 3 — Gerar Tráfego

No terminal do Mininet, inicie o servidor **iperf3**:

```bash
h2 iperf3 -s -p 5001 &
```

Em seguida, gere o tráfego **eMBB**, responsável pela saturação do enlace:

```bash
h1 iperf3 -c 10.0.0.2 -p 5001 -b 100M -t 60 &
```

Paralelamente, inicie o monitoramento do atraso (RTT):

```bash
h1 ping 10.0.0.2 -i 0.2
```

---

## Passo 4 — Executar o Gatilho de QoS

Em um terceiro terminal (fora do Mininet), conceda permissão de execução ao script:

```bash
chmod +x gatilho_qos.sh
```

Execute o monitor de QoS:

```bash
./gatilho_qos.sh
```

Sempre que o RTT ultrapassar **5 ms**, o script enviará automaticamente uma requisição REST ao controlador:

```bash
curl -X POST http://127.0.0.1:8080/qos/trigger
```

O controlador instalará dinamicamente uma regra OpenFlow que redirecionará o fluxo uRLLC para a fila prioritária configurada no Open vSwitch.

---

# 🔄 Fluxo de Funcionamento

```text
             Tráfego eMBB
                   │
                   ▼
          Congestionamento
                   │
                   ▼
        Monitoramento do RTT
         (gatilho_qos.sh)
                   │
          RTT > 5 ms ?
             │          │
            Não        Sim
             │          │
             │          ▼
             │   POST /qos/trigger
             │          │
             │          ▼
             │  Controlador Ryu
             │          │
             │  OFPFlowMod
             │  SetQueue(1)
             │          │
             ▼          ▼
        Operação    Fila uRLLC
         Normal      Prioritária
```

---

# 🛠 Tecnologias Utilizadas

- Python 3
- Mininet
- Open vSwitch (OVS)
- Ryu SDN Framework
- OpenFlow 1.3
- Linux HTB (Hierarchical Token Bucket)
- REST API
- Shell Script
- iperf3
- curl

---

# 👥 Autores

**Eduardo Silva dos Santos**

Programa de Pós-Graduação em Tecnologias da Informação (PPGTI)  
Instituto Federal da Paraíba (IFPB)  
📧 eduardo.santos.5@academico.ifpb.edu.br

<br>

**Bruno da Silva Alencar**

Programa de Pós-Graduação em Tecnologias da Informação (PPGTI)  
Instituto Federal da Paraíba (IFPB)  
📧 bruno-alencar.ba@academico.ifpb.edu.br

---

Instituto Federal de Educação, Ciência e Tecnologia da Paraíba (IFPB)  
João Pessoa – PB – Brasil