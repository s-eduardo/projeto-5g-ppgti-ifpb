# Arquivo: controlador.py
# Execução: ryu-manager controlador.py

from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet
from ryu.app.wsgi import ControllerBase, WSGIApplication, route
import json
from webob import Response

class ClosedLoopQoS(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    _CONTEXTS = {'wsgi': WSGIApplication}

    def __init__(self, *args, **kwargs):
        super(ClosedLoopQoS, self).__init__(*args, **kwargs)
        self.mac_to_port = {}
        self.datapaths = {}

        # Registro da API REST
        wsgi = kwargs['wsgi']
        wsgi.register(ClosedLoopController, {'closedloop_app': self})

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        self.datapaths[datapath.id] = datapath

        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                          ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(datapath, 0, match, actions)

    def add_flow(self, datapath, priority, match, actions, buffer_id=None):
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        if buffer_id:
            mod = parser.OFPFlowMod(datapath=datapath, buffer_id=buffer_id,
                                    priority=priority, match=match,
                                    instructions=inst)
        else:
            mod = parser.OFPFlowMod(datapath=datapath, priority=priority,
                                    match=match, instructions=inst)
        datapath.send_msg(mod)

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def _packet_in_handler(self, ev):
        msg = ev.msg
        datapath = msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        in_port = msg.match['in_port']

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocols(ethernet.ethernet)[0]

        dpid = datapath.id
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][eth.src] = in_port

        out_port = self.mac_to_port[dpid].get(eth.dst, ofproto.OFPP_FLOOD)

        actions = [parser.OFPActionOutput(out_port)]

        if out_port != ofproto.OFPP_FLOOD:
            match = parser.OFPMatch(in_port=in_port, eth_dst=eth.dst, eth_src=eth.src)
            if msg.buffer_id != ofproto.OFP_NO_BUFFER:
                self.add_flow(datapath, 1, match, actions, msg.buffer_id)
                return
            else:
                self.add_flow(datapath, 1, match, actions)

        data = None
        if msg.buffer_id == ofproto.OFP_NO_BUFFER:
            data = msg.data

        out = parser.OFPPacketOut(datapath=datapath, buffer_id=msg.buffer_id,
                                  in_port=in_port, actions=actions, data=data)
        datapath.send_msg(out)

    def trigger_qos_urllc(self, tcp_port=5555):
        """
        Engatilha o remanejamento para a fila de alta prioridade.
        """
        self.logger.info(f"ALERTA: Latência crítica detectada! Aplicando Queue 1 para porta TCP {tcp_port}.")
        for dp_id, datapath in self.datapaths.items():
            ofproto = datapath.ofproto
            parser = datapath.ofproto_parser

            # Match para tráfego IPv4 TCP crítico
            match = parser.OFPMatch(eth_type=0x0800, ip_proto=6, tcp_dst=tcp_port)

            # Action: Enfileirar na Queue 1 e encaminhar
            actions = [parser.OFPActionSetQueue(queue_id=1),
                       parser.OFPActionOutput(ofproto.OFPP_NORMAL)]

            self.add_flow(datapath, priority=100, match=match, actions=actions)

class ClosedLoopController(ControllerBase):
    def __init__(self, req, link, data, **config):
        super(ClosedLoopController, self).__init__(req, link, data, **config)
        self.app = data['closedloop_app']

    @route('closedloop', '/qos/trigger', methods=['POST'])
    def trigger_qos(self, req, **kwargs):
        self.app.trigger_qos_urllc(tcp_port=5555)
        return Response(status=200, body=json.dumps({"status": "QoS applied"}).encode('utf-8'), content_type='application/json')