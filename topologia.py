#!/usr/bin/env python3
# Arquivo: topologia.py

from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from mininet.link import TCLink
import subprocess

def setup_qos_queues():
    """
    Configura as filas QoS (Queue 0: eMBB, Queue 1: uRLLC) nos switches OVS
    usando o comando ovs-vsctl no sistema operacional hospedeiro.
    """
    info("*** Configurando Filas QoS nos roteadores (OVS)\n")
    switches = ['s1', 's2', 's3', 's4']
    for sw in switches:
        # Limpa configurações de QoS pré-existentes
        subprocess.call('ovs-vsctl --all destroy QoS', shell=True)
        subprocess.call('ovs-vsctl --all destroy Queue', shell=True)

        # Configura as portas 1 e 2 de cada switch com 2 filas
        # Fila 0 (Padrão/eMBB): máx 100Mbps
        # Fila 1 (Prioritária/uRLLC): mín 10Mbps, máx 100Mbps
        for port in [1, 2]:
            ifname = f"{sw}-eth{port}"
            cmd = (f"ovs-vsctl set port {ifname} qos=@newqos -- "
                   f"--id=@newqos create QoS type=linux-htb other-config:max-rate=100000000 queues=0=@q0,1=@q1 -- "
                   f"--id=@q0 create Queue other-config:max-rate=100000000 -- "
                   f"--id=@q1 create Queue other-config:min-rate=10000000 other-config:max-rate=100000000")
            subprocess.call(cmd, shell=True, stderr=subprocess.DEVNULL)

def topologia_5g():
    setLogLevel('info')

    info("*** Criando a Rede Mininet\n")
    # Instancia a rede com Controlador Remoto (Ryu) e Links com suporte a restrições
    net = Mininet(controller=RemoteController, switch=OVSKernelSwitch, link=TCLink)

    info("*** Adicionando Controlador Remoto (Ryu)\n")
    c0 = net.addController('c0', controller=RemoteController, ip='127.0.0.1', port=6633)

    info("*** Adicionando Hosts (Estações)\n")
    h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02')

    info("*** Adicionando Switches (Roteadores de Transporte)\n")
    s1 = net.addSwitch('s1', protocols='OpenFlow13')
    s2 = net.addSwitch('s2', protocols='OpenFlow13')
    s3 = net.addSwitch('s3', protocols='OpenFlow13')
    s4 = net.addSwitch('s4', protocols='OpenFlow13')

    info("*** Criando Links (Topologia Diamante)\n")
    net.addLink(h1, s1, bw=1000, delay='0.5ms')
    net.addLink(s1, s2, bw=100, delay='1ms')
    net.addLink(s1, s3, bw=100, delay='1ms')
    net.addLink(s2, s4, bw=100, delay='1ms')
    #net.addLink(s3, s4, bw=100, delay='1ms')
    net.addLink(s4, h2, bw=1000, delay='0.5ms')

    info("*** Iniciando a Rede\n")
    net.start()

    # Aplica as filas nas interfaces
    setup_qos_queues()

    info("*** Executando CLI\n")
    CLI(net)

    info("*** Parando a Rede\n")
    net.stop()

if __name__ == '__main__':
    topologia_5g()